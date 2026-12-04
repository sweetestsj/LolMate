"""Adversarial QA tests for M1 deterministic macro rule engine."""

from lolmate.engine import analyze_match
from lolmate.fixtures import DEMO_PUUID, load_fixture_pair
from lolmate.riot.models import MatchData, TimelineData

BANNED_FILLER_PHRASES = (
    "as an ai",
    "great job!",
    "remember to",
    "in this clip",
    "here is a tip",
    "overall, you",
)


def _word_count(text: str) -> int:
    return len(text.strip().split())


def test_all_tips_strictly_under_25_words_and_zero_filler() -> None:
    match, timeline = load_fixture_pair("sample")
    for lang in ("en", "ko"):
        review = analyze_match(match, timeline, puuid=DEMO_PUUID, lang=lang)  # type: ignore[arg-type]
        for moment in review.moments:
            wc = _word_count(moment.coaching_tip)
            assert 1 <= wc <= 25, f"{lang} tip too long ({wc} words): {moment.coaching_tip}"
            lower = moment.coaching_tip.lower()
            for banned in BANNED_FILLER_PHRASES:
                assert banned not in lower, f"Filler '{banned}' found in: {moment.coaching_tip}"


def test_empty_timeline_does_not_crash() -> None:
    match, _ = load_fixture_pair("sample")
    empty_timeline = TimelineData.model_validate(
        {
            "metadata": {"matchId": match.metadata.matchId, "participants": []},
            "info": {"frameInterval": 60000, "frames": []},
        }
    )
    review = analyze_match(match, empty_timeline, puuid=DEMO_PUUID, lang="en")
    assert review.moments == []
    assert review.is_remake is False
    assert review.perceived_rank.score >= 5


def test_corrupt_event_fields_and_extra_riot_keys_tolerated() -> None:
    match, timeline = load_fixture_pair("sample")
    raw_match = match.model_dump()
    raw_match["info"]["unexpectedRiotV6Field"] = {"nested": True}
    raw_timeline = timeline.model_dump()
    raw_timeline["info"]["frames"][0]["events"].append(
        {"type": "UNKNOWN_FUTURE_EVENT", "timestamp": 250000, "mysteryField": 123}
    )
    parsed_match = MatchData.model_validate(raw_match)
    parsed_timeline = TimelineData.model_validate(raw_timeline)

    review = analyze_match(parsed_match, parsed_timeline, puuid=DEMO_PUUID, lang="en")
    assert 5 <= len(review.moments) <= 8


def test_aram_and_unsupported_queues_skip_sr_macro_rules() -> None:
    match, timeline = load_fixture_pair("sample")
    aram_raw = match.model_dump()
    aram_raw["info"]["queueId"] = 450  # ARAM
    aram_match = MatchData.model_validate(aram_raw)

    review_en = analyze_match(aram_match, timeline, puuid=DEMO_PUUID, lang="en")
    review_ko = analyze_match(aram_match, timeline, puuid=DEMO_PUUID, lang="ko")

    assert review_en.is_unsupported_queue is True
    assert review_en.moments == []
    assert "ARAM" in review_en.main_habit_takeaway

    assert review_ko.is_unsupported_queue is True
    assert review_ko.moments == []
    assert "칼바람" in review_ko.main_habit_takeaway


def test_null_riot_participant_strings_coerced_safely() -> None:
    match, timeline = load_fixture_pair("sample")
    raw = match.model_dump()
    for p in raw["info"]["participants"]:
        if p["puuid"] == DEMO_PUUID:
            p["teamPosition"] = None
            p["individualPosition"] = None
            p["championName"] = None
    parsed = MatchData.model_validate(raw)
    review = analyze_match(parsed, timeline, puuid=DEMO_PUUID, lang="en")
    assert review.champion == "Unknown"
    assert review.role == "FLEX"
    assert 5 <= len(review.moments) <= 8
