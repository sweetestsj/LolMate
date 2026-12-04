"""0 ms deterministic macro rule engine (?? Hard Blunder, ? Soft Blunder, ✓ Best Play)."""

from collections import Counter

from lolmate.config import Language
from lolmate.engine.models import (
    CoachingMoment,
    MatchReview,
    MomentStatsSnapshot,
    MomentSymbol,
    MomentType,
    PerceivedRank,
)
from lolmate.i18n.coaching import (
    format_rank_label,
    format_rule_copy,
    get_habit_takeaway,
    objective_label,
)
from lolmate.riot.models import (
    MatchData,
    ParticipantFrame,
    ParticipantStats,
    TimelineData,
    TimelineEvent,
)

REMAKE_THRESHOLD_SEC = 300
MAX_MOMENTS = 8
DEDUPE_WINDOW_MS = 35_000
# Official Summoner's Rift queues (Draft, Ranked Solo/Flex, Quickplay/Swiftplay, Clash, Co-op vs AI)
SUPPORTED_SR_QUEUE_IDS = frozenset(
    {400, 420, 430, 440, 480, 490, 700, 830, 840, 850, 870, 880, 890}
)

_SYMBOL_BY_TYPE: dict[MomentType, MomentSymbol] = {
    "hard_blunder": "??",
    "soft_blunder": "?",
    "best_play": "✓",
}

_RANK_BRACKETS: list[tuple[int, str, str]] = [
    (93, "Master", ""),
    (86, "Diamond", "II"),
    (80, "Diamond", "IV"),
    (73, "Emerald", "II"),
    (66, "Emerald", "IV"),
    (59, "Platinum", "II"),
    (52, "Platinum", "IV"),
    (44, "Gold", "II"),
    (36, "Gold", "IV"),
    (27, "Silver", "II"),
    (18, "Bronze", "II"),
    (0, "Iron", "II"),
]


def format_timestamp(ms: int) -> str:
    total_sec = max(0, ms // 1000)
    minutes, seconds = divmod(total_sec, 60)
    return f"{minutes:02d}:{seconds:02d}"


def _nearest_pframe(
    timeline: TimelineData,
    participant_id: int,
    timestamp_ms: int,
) -> tuple[ParticipantFrame | None, int]:
    """Return the player's closest ParticipantFrame and gold diff vs lane/role peer."""
    if not timeline.info.frames:
        return None, 0
    best_frame = min(timeline.info.frames, key=lambda f: abs(f.timestamp - timestamp_ms))
    pframe = best_frame.participantFrames.get(str(participant_id))
    if pframe is None:
        return None, 0

    # Compare against opponent in the corresponding slot (1<->6, 2<->7, ..., 5<->10).
    opp_id = participant_id + 5 if participant_id <= 5 else participant_id - 5
    opp_frame = best_frame.participantFrames.get(str(opp_id))
    gold_diff = (pframe.totalGold - opp_frame.totalGold) if opp_frame else 0
    return pframe, gold_diff


def _is_deep_in_enemy_half(team_id: int, x: int, y: int) -> bool:
    """Summoner's Rift map is ~14870x14980; blue base=(0,0), red base=(14870,14980)."""
    if x <= 0 and y <= 0:
        return False
    diag = x + y
    return diag >= 16500 if team_id == 100 else diag <= 13000


def _collect_all_events(timeline: TimelineData) -> list[TimelineEvent]:
    events: list[TimelineEvent] = []
    for frame in timeline.info.frames:
        events.extend(frame.events)
    events.sort(key=lambda e: e.timestamp)
    return events


def _build_snapshot(
    timeline: TimelineData,
    participant_id: int,
    timestamp_ms: int,
    x: int = 0,
    y: int = 0,
    objective: str | None = None,
    bounty: int | None = None,
) -> MomentStatsSnapshot:
    pframe, gold_diff = _nearest_pframe(timeline, participant_id, timestamp_ms)
    pos_x = x or (pframe.position.x if pframe and pframe.position else 0)
    pos_y = y or (pframe.position.y if pframe and pframe.position else 0)
    return MomentStatsSnapshot(
        gold_total=pframe.totalGold if pframe else 0,
        unspent_gold=pframe.currentGold if pframe else 0,
        gold_diff=gold_diff,
        cs=pframe.total_cs if pframe else 0,
        level=pframe.level if pframe else 1,
        x=pos_x,
        y=pos_y,
        objective=objective,
        bounty=bounty,
    )


def _compute_perceived_rank(
    player: ParticipantStats,
    duration_sec: int,
    hard_blunders: int,
    soft_blunders: int,
    best_plays: int,
    lang: Language,
) -> PerceivedRank:
    minutes = max(1.0, duration_sec / 60.0)
    kda_ratio = (player.kills + player.assists) / max(1, player.deaths)
    cs_per_min = player.total_cs / minutes
    vision_per_min = player.visionScore / minutes
    deaths_per_min = player.deaths / minutes

    score = 45.0
    score += min(18.0, kda_ratio * 4.2)
    score += min(16.0, max(0.0, (cs_per_min - 3.5) * 3.2))
    score += min(10.0, vision_per_min * 6.5)
    score += 7.0 if player.win else -4.0
    score -= min(18.0, deaths_per_min * 38.0)
    score -= hard_blunders * 6.5
    score -= soft_blunders * 2.5
    score += best_plays * 3.5

    clamped = max(5, min(99, round(score)))
    tier, division = "Iron", "II"
    for min_score, t, div in _RANK_BRACKETS:
        if clamped >= min_score:
            tier, division = t, div
            break

    return PerceivedRank(
        tier=tier,
        division=division,
        score=clamped,
        label=format_rank_label(tier, division, lang),
    )


def _select_moments(candidates: list[CoachingMoment]) -> list[CoachingMoment]:
    """Deduplicate within 35s window, pick 5-8 highest-leverage moments, sort chronologically."""
    if not candidates:
        return []

    # Sort by severity descending to keep highest-leverage moment in each time window.
    ranked = sorted(candidates, key=lambda m: (-m.severity_score, m.timestamp_ms))
    deduped: list[CoachingMoment] = []
    for cand in ranked:
        if any(abs(cand.timestamp_ms - kept.timestamp_ms) < DEDUPE_WINDOW_MS for kept in deduped):
            continue
        deduped.append(cand)
        if len(deduped) >= MAX_MOMENTS:
            break

    deduped.sort(key=lambda m: m.timestamp_ms)
    return deduped


def analyze_match(
    match: MatchData,
    timeline: TimelineData,
    puuid: str,
    lang: Language = "en",
) -> MatchReview:
    """Run 0 ms deterministic macro rule engine on a Riot Match-v5 + Timeline pair."""
    player = match.find_participant(puuid)
    if player is None:
        raise ValueError(
            f"Participant puuid '{puuid}' not found in match '{match.metadata.matchId}'"
        )

    duration_sec = max(0, match.info.gameDuration)
    minutes = max(1.0, duration_sec / 60.0)
    cs_per_min = round(player.total_cs / minutes, 1)
    kda_str = f"{player.kills}/{player.deaths}/{player.assists}"

    if match.info.queueId not in SUPPORTED_SR_QUEUE_IDS:
        rank = PerceivedRank(
            tier="Unranked",
            division="",
            score=50,
            label="언랭크" if lang == "ko" else "Unranked",
        )
        return MatchReview(
            match_id=match.metadata.matchId,
            champion=player.championName,
            role=player.role_label,
            win=player.win,
            duration_sec=duration_sec,
            kda=kda_str,
            cs_per_min=cs_per_min,
            vision_score=player.visionScore,
            lang=lang,
            perceived_rank=rank,
            main_habit_takeaway=get_habit_takeaway("unsupported_queue", lang),
            moments=[],
            is_remake=False,
            is_unsupported_queue=True,
            ai_used=False,
        )

    if duration_sec < REMAKE_THRESHOLD_SEC:
        rank = PerceivedRank(
            tier="Unranked",
            division="",
            score=50,
            label="언랭크" if lang == "ko" else "Unranked",
        )
        return MatchReview(
            match_id=match.metadata.matchId,
            champion=player.championName,
            role=player.role_label,
            win=player.win,
            duration_sec=duration_sec,
            kda=kda_str,
            cs_per_min=cs_per_min,
            vision_score=player.visionScore,
            lang=lang,
            perceived_rank=rank,
            main_habit_takeaway=get_habit_takeaway("remake", lang),
            moments=[],
            is_remake=True,
            ai_used=False,
        )

    pid = player.participantId
    teammate_ids = {p.participantId for p in match.info.participants if p.teamId == player.teamId}
    enemy_ids = {p.participantId for p in match.info.participants if p.teamId != player.teamId}
    events = _collect_all_events(timeline)

    enemy_objectives = [
        e
        for e in events
        if e.type == "ELITE_MONSTER_KILL"
        and e.killerId in enemy_ids
        and (e.monsterType or "") in {"DRAGON", "BARON_NASHOR", "RIFTHERALD", "HORDE", "ATAKHAN"}
    ]

    candidates: list[CoachingMoment] = []
    moment_idx = 0

    def add_moment(
        timestamp_ms: int,
        moment_type: MomentType,
        rule_id: str,
        severity_score: float,
        snapshot: MomentStatsSnapshot,
        **copy_kwargs: str | int,
    ) -> None:
        nonlocal moment_idx
        moment_idx += 1
        title, tip, recall = format_rule_copy(rule_id, lang, **copy_kwargs)
        candidates.append(
            CoachingMoment(
                id=f"m{moment_idx}_{rule_id}",
                timestamp_ms=timestamp_ms,
                timestamp_label=format_timestamp(timestamp_ms),
                moment_type=moment_type,
                symbol=_SYMBOL_BY_TYPE[moment_type],
                rule_id=rule_id,
                severity_score=severity_score,
                title=title,
                coaching_tip=tip,
                active_recall_prompt=recall,
                stats_snapshot=snapshot,
                source="deterministic",
            )
        )

    # 1. Analyze player deaths (Pre-objective death, Unspent-gold death, Isolated overextend)
    for ev in events:
        if ev.type != "CHAMPION_KILL" or ev.victimId != pid:
            continue
        ts = ev.timestamp
        pos_x = ev.position.x if ev.position else 0
        pos_y = ev.position.y if ev.position else 0
        snap = _build_snapshot(timeline, pid, ts, x=pos_x, y=pos_y, bounty=ev.bounty)

        # Check if enemy took an elite objective within 45s after this death
        upcoming_obj = next(
            (o for o in enemy_objectives if 0 < (o.timestamp - ts) <= 45_000),
            None,
        )
        if upcoming_obj is not None:
            lead_sec = max(1, (upcoming_obj.timestamp - ts) // 1000)
            snap.objective = upcoming_obj.monsterType
            add_moment(
                ts,
                "hard_blunder",
                "pre_objective_death",
                severity_score=96.0 - (lead_sec * 0.2),
                snapshot=snap,
                objective=objective_label(upcoming_obj.monsterType, lang),
                lead_sec=lead_sec,
            )
            continue

        if snap.unspent_gold >= 1300:
            add_moment(
                ts,
                "hard_blunder",
                "unspent_gold_death",
                severity_score=84.0 + min(10.0, (snap.unspent_gold - 1300) / 200.0),
                snapshot=snap,
                unspent_gold=snap.unspent_gold,
            )
            continue

        if _is_deep_in_enemy_half(player.teamId, snap.x, snap.y):
            add_moment(
                ts,
                "hard_blunder",
                "isolated_overextend_death",
                severity_score=80.0,
                snapshot=snap,
            )
            continue

        # Fallback soft blunder for general mid/late unforced death
        if ts >= 360_000:
            add_moment(
                ts,
                "soft_blunder",
                "isolated_overextend_death",
                severity_score=62.0,
                snapshot=snap,
            )

    # 2. Analyze player kills / skirmish wins (Best Play)
    for ev in events:
        if ev.type != "CHAMPION_KILL":
            continue
        involved = ev.killerId == pid or pid in ev.assistingParticipantIds
        if not involved:
            continue
        ts = ev.timestamp
        # Check player didn't die within 10s of this kill
        died_right_after = any(
            d.type == "CHAMPION_KILL" and d.victimId == pid and 0 <= (d.timestamp - ts) <= 10_000
            for d in events
        )
        if died_right_after:
            continue

        is_solo_kill = ev.killerId == pid and not ev.assistingParticipantIds
        kill_tag = (
            ("솔로킬" if lang == "ko" else "solo kill")
            if is_solo_kill
            else ("교전 킬" if lang == "ko" else "skirmish kill")
        )
        pos_x = ev.position.x if ev.position else 0
        pos_y = ev.position.y if ev.position else 0
        snap = _build_snapshot(timeline, pid, ts, x=pos_x, y=pos_y, bounty=ev.bounty)
        base_sev = 79.0 if is_solo_kill else (72.0 if ev.killerId == pid else 65.0)
        add_moment(
            ts,
            "best_play",
            "clutch_skirmish_win",
            severity_score=base_sev,
            snapshot=snap,
            kill_tag=kill_tag,
        )

    # 3. Analyze allied objective secures (Best Play)
    for ev in events:
        if ev.type == "ELITE_MONSTER_KILL" and (
            ev.killerId == pid or pid in ev.assistingParticipantIds or ev.killerId in teammate_ids
        ):
            if ev.killerId != pid and pid not in ev.assistingParticipantIds:
                continue
            pos_x = ev.position.x if ev.position else 0
            pos_y = ev.position.y if ev.position else 0
            snap = _build_snapshot(
                timeline, pid, ev.timestamp, x=pos_x, y=pos_y, objective=ev.monsterType
            )
            sev = 88.0 if ev.monsterType == "BARON_NASHOR" else 81.0
            add_moment(
                ev.timestamp,
                "best_play",
                "objective_secured_play",
                severity_score=sev,
                snapshot=snap,
                objective=objective_label(ev.monsterType, lang),
            )
        elif ev.type == "BUILDING_KILL" and (
            ev.killerId == pid or pid in ev.assistingParticipantIds
        ):
            pos_x = ev.position.x if ev.position else 0
            pos_y = ev.position.y if ev.position else 0
            snap = _build_snapshot(
                timeline, pid, ev.timestamp, x=pos_x, y=pos_y, objective=ev.buildingType
            )
            add_moment(
                ev.timestamp,
                "best_play",
                "objective_secured_play",
                severity_score=74.0,
                snapshot=snap,
                objective=objective_label(ev.buildingType or "TOWER_BUILDING", lang),
            )

    # 4. Analyze timeline frames for CS tempo dips & unspent-gold recall delays (Soft Blunder)
    frames = timeline.info.frames
    for idx in range(2, len(frames)):
        cur_frame = frames[idx]
        prev_frame = frames[idx - 2]
        cur_pf = cur_frame.participantFrames.get(str(pid))
        prev_pf = prev_frame.participantFrames.get(str(pid))
        if not cur_pf or not prev_pf:
            continue

        # Unspent gold tempo warning (>= 1600g held in a frame)
        if cur_frame.timestamp >= 420_000 and cur_pf.currentGold >= 1600:
            snap = _build_snapshot(timeline, pid, cur_frame.timestamp)
            add_moment(
                cur_frame.timestamp,
                "soft_blunder",
                "unspent_gold_tempo",
                severity_score=70.0 + min(8.0, (cur_pf.currentGold - 1600) / 300.0),
                snapshot=snap,
                unspent_gold=cur_pf.currentGold,
            )

        # CS tempo dip between minutes 8-20 for non-support roles
        if player.role_label != "SUPPORT" and 480_000 <= cur_frame.timestamp <= 1_200_000:
            cs_delta = cur_pf.total_cs - prev_pf.total_cs
            if cs_delta <= 6:
                snap = _build_snapshot(timeline, pid, cur_frame.timestamp)
                add_moment(
                    cur_frame.timestamp,
                    "soft_blunder",
                    "cs_tempo_dip",
                    severity_score=67.0 - cs_delta,
                    snapshot=snap,
                    cs_delta=max(0, cs_delta),
                )

    # 5. Proactive vision control (Best Play)
    for ev in events:
        if ev.type == "WARD_KILL" and ev.killerId == pid and ev.timestamp >= 300_000:
            snap = _build_snapshot(timeline, pid, ev.timestamp)
            add_moment(
                ev.timestamp,
                "best_play",
                "vision_control_play",
                severity_score=60.0,
                snapshot=snap,
            )

    selected = _select_moments(candidates)

    hard_count = sum(1 for m in selected if m.moment_type == "hard_blunder")
    soft_count = sum(1 for m in selected if m.moment_type == "soft_blunder")
    best_count = sum(1 for m in selected if m.moment_type == "best_play")

    rank = _compute_perceived_rank(
        player=player,
        duration_sec=duration_sec,
        hard_blunders=hard_count,
        soft_blunders=soft_count,
        best_plays=best_count,
        lang=lang,
    )

    blunder_rules = [
        m.rule_id for m in selected if m.moment_type in ("hard_blunder", "soft_blunder")
    ]
    top_habit_rule = Counter(blunder_rules).most_common(1)[0][0] if blunder_rules else "clean_game"

    return MatchReview(
        match_id=match.metadata.matchId,
        champion=player.championName,
        role=player.role_label,
        win=player.win,
        duration_sec=duration_sec,
        kda=kda_str,
        cs_per_min=cs_per_min,
        vision_score=player.visionScore,
        lang=lang,
        perceived_rank=rank,
        main_habit_takeaway=get_habit_takeaway(top_habit_rule, lang),
        moments=selected,
        is_remake=False,
        ai_used=False,
    )
