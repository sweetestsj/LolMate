"""Deterministic bilingual (EN / 한국어) coaching templates (<= 25 words, zero filler)."""

from lolmate.config import Language

OBJECTIVE_NAMES: dict[Language, dict[str, str]] = {
    "en": {
        "DRAGON": "Dragon",
        "BARON_NASHOR": "Baron",
        "RIFTHERALD": "Rift Herald",
        "HORDE": "Voidgrubs",
        "ATAKHAN": "Atakhan",
        "TOWER_BUILDING": "Turret",
        "INHIBITOR_BUILDING": "Inhibitor",
    },
    "ko": {
        "DRAGON": "드래곤",
        "BARON_NASHOR": "바론",
        "RIFTHERALD": "협곡의 전령",
        "HORDE": "공허 유충",
        "ATAKHAN": "아타칸",
        "TOWER_BUILDING": "포탑",
        "INHIBITOR_BUILDING": "억제기",
    },
}

TIER_LABELS_KO: dict[str, str] = {
    "Iron": "아이언",
    "Bronze": "브론즈",
    "Silver": "실버",
    "Gold": "골드",
    "Platinum": "플래티넘",
    "Emerald": "에메랄드",
    "Diamond": "다이아몬드",
    "Master": "마스터",
    "Grandmaster": "그랜드마스터",
    "Challenger": "챌린저",
}

RULE_COPY: dict[str, dict[Language, dict[str, str]]] = {
    "pre_objective_death": {
        "en": {
            "title": "Pre-{objective} Death",
            "tip": "Died {lead_sec}s before enemy {objective}; reset 45s earlier and sweep river with teammates instead of walking up solo.",
            "recall": "Enemy {objective} spawns in {lead_sec}s. What is your highest-value setup play here?",
        },
        "ko": {
            "title": "{objective} 직전 데스",
            "tip": "상대 {objective} {lead_sec}초 전 데스. 45초 전 귀환 후 팀원과 강가 시야부터 장악하세요.",
            "recall": "{objective} {lead_sec}초 전 상황입니다. 여기서 가장 좋은 사전 운영은 무엇일까요?",
        },
    },
    "isolated_overextend_death": {
        "en": {
            "title": "Overextended Solo Death",
            "tip": "Pushed deep with zero nearby allies; crash the wave safely and hover fog until enemy jungler shows.",
            "recall": "You are pushed deep with no allies nearby. Should you hit tower or reset?",
        },
        "ko": {
            "title": "고립된 깊은 라인 데스",
            "tip": "주변 아군 없이 깊게 진입해 데스. 웨이브만 밀어 넣고 상대 정글 위치 확인 전엔 빠지세요.",
            "recall": "아군 지원 없이 깊게 들어온 상황입니다. 포탑 압박과 귀환 중 무엇이 맞을까요?",
        },
    },
    "unspent_gold_death": {
        "en": {
            "title": "Fought Holding {unspent_gold}g",
            "tip": "Took a lethal fight sitting on {unspent_gold}g; shove the cannon wave and base to convert gold into item spikes.",
            "recall": "You are holding {unspent_gold}g unspent. What is the disciplined macro play right now?",
        },
        "ko": {
            "title": "{unspent_gold}골드 미사용 교전 데스",
            "tip": "{unspent_gold}골드를 들고 싸우다 데스. 라인을 밀고 먼저 귀환해 아이템 격차부터 만드세요.",
            "recall": "미사용 골드가 {unspent_gold}골드 있습니다. 교전 전 최선의 선택은 무엇일까요?",
        },
    },
    "cs_tempo_dip": {
        "en": {
            "title": "Mid-Game CS Tempo Drop",
            "tip": "Lost wave tempo ({cs_delta} CS over 2 min); catch side waves before grouping mid so gold income stays steady.",
            "recall": "No neutral objective is up for 60s. Where should you collect guaranteed gold?",
        },
        "ko": {
            "title": "중반 CS 템포 저하",
            "tip": "2분간 CS {cs_delta}개 획득에 그침. 오브젝트 전 사이드 웨이브를 먼저 받아 성장 템포를 유지하세요.",
            "recall": "오브젝트까지 60초 남았습니다. 가장 안정적으로 골드를 챙길 동선은 어디일까요?",
        },
    },
    "unspent_gold_tempo": {
        "en": {
            "title": "Delayed Recall ({unspent_gold}g)",
            "tip": "Stayed on map holding {unspent_gold}g; take a clean reset window before the next skirmish to bring full combat stats.",
            "recall": "You have {unspent_gold}g in pocket between waves. When should you recall?",
        },
        "ko": {
            "title": "귀환 지연 ({unspent_gold}골드)",
            "tip": "{unspent_gold}골드를 들고 맵에 잔류. 다음 교전 전 깔끔한 귀환 타이밍을 잡아 화력을 채우세요.",
            "recall": "{unspent_gold}골드를 보유한 상태입니다. 언제 귀환하는 것이 최선일까요?",
        },
    },
    "objective_secured_play": {
        "en": {
            "title": "Secured {objective}",
            "tip": "Converted map priority into {objective}; keep syncing wave pushes with your jungler 30s before spawns.",
            "recall": "Your team has lane priority here. How do you turn it into permanent map advantage?",
        },
        "ko": {
            "title": "{objective} 확보 성공",
            "tip": "라인 주도권을 {objective} 확보로 연결. 다음에도 생성 30초 전 정글과 합류 타이밍을 맞추세요.",
            "recall": "아군이 라인 주도권을 쥔 상황입니다. 이를 어떤 오브젝트 이득으로 굴릴 수 있을까요?",
        },
    },
    "clutch_skirmish_win": {
        "en": {
            "title": "High-Value Skirmish Win",
            "tip": "Won a clean {kill_tag} without dying; immediately push nearby waves or plates to compound the kill gold.",
            "recall": "You just won the skirmish cleanly. What is the immediate follow-up objective?",
        },
        "ko": {
            "title": "핵심 교전 승리",
            "tip": "노데스로 {kill_tag} 교전 승리. 킬 직후 주변 웨이브와 포탑 채굴로 이득을 즉시 굴리세요.",
            "recall": "교전에서 깔끔하게 승리했습니다. 직후 가장 먼저 챙겨야 할 이득은 무엇일까요?",
        },
    },
    "vision_control_play": {
        "en": {
            "title": "Proactive Objective Vision",
            "tip": "Cleared or placed key river vision ahead of fights; strong fog control prevents facechecks and enables picks.",
            "recall": "Before contesting river, how do you secure safe entry for your team?",
        },
        "ko": {
            "title": "오브젝트 선시야 장악",
            "tip": "교전 전 핵심 시야 확보 성공. 선시야 장악이 페이스체크를 막고 먼저 여는 각을 만듭니다.",
            "recall": "강가 진입 전 아군이 안전하게 자리 잡으려면 무엇부터 해야 할까요?",
        },
    },
}

HABIT_TAKEAWAYS: dict[str, dict[Language, str]] = {
    "pre_objective_death": {
        "en": "Main habit: Reset 45s before Dragon/Baron and enter river with teammates.",
        "ko": "핵심 습관: 용·바론 45초 전 귀환하고 팀원과 함께 강가 시야를 잡으세요.",
    },
    "isolated_overextend_death": {
        "en": "Main habit: Crash the wave and back off whenever enemy jungle is missing.",
        "ko": "핵심 습관: 상대 정글이 안 보이면 웨이브만 밀고 깊게 남지 마세요.",
    },
    "unspent_gold_death": {
        "en": "Main habit: Base at 1300g+ instead of fighting on unspent gold.",
        "ko": "핵심 습관: 1300골드 이상 모이면 싸우기 전에 먼저 귀환해 템을 뽑으세요.",
    },
    "unspent_gold_tempo": {
        "en": "Main habit: Spend 1500g+ spikes cleanly before contesting neutral objectives.",
        "ko": "핵심 습관: 오브젝트 교전 전 1500골드 이상은 반드시 아이템으로 바꾸세요.",
    },
    "cs_tempo_dip": {
        "en": "Main habit: Catch side waves between objectives to stop mid-game CS drops.",
        "ko": "핵심 습관: 오브젝트 사이 사이드 웨이브를 놓치지 말고 CS 템포를 지키세요.",
    },
    "clean_game": {
        "en": "Main habit: Keep pairing early resets with objective priority—clean macro game.",
        "ko": "핵심 습관: 깔끔한 매크로 경기였습니다. 선귀환과 오브젝트 합류 습관을 유지하세요.",
    },
    "remake": {
        "en": "Remake detected (<5 min): no macro blunders recorded.",
        "ko": "다시하기 경기(5분 미만): 분석할 매크로 실수가 없습니다.",
    },
    "unsupported_queue": {
        "en": "Non-Summoner's Rift queue (e.g., ARAM): Summoner's Rift macro coaching skipped.",
        "ko": "소환사의 협곡 외 모드(예: 칼바람 나락): 협곡 매크로 코칭을 건너뜁니다.",
    },
}


def objective_label(raw: str | None, lang: Language) -> str:
    key = (raw or "DRAGON").upper()
    return OBJECTIVE_NAMES[lang].get(key, OBJECTIVE_NAMES[lang]["DRAGON"])


def format_rank_label(tier: str, division: str, lang: Language) -> str:
    if lang == "ko":
        tier_ko = TIER_LABELS_KO.get(tier, tier)
        return f"{tier_ko} {division}".strip()
    return f"{tier} {division}".strip()


def format_rule_copy(
    rule_id: str,
    lang: Language,
    **kwargs: str | int,
) -> tuple[str, str, str]:
    """Return (title, coaching_tip, active_recall_prompt) for a rule in EN or KO."""
    entry = RULE_COPY[rule_id][lang]
    return (
        entry["title"].format(**kwargs),
        entry["tip"].format(**kwargs),
        entry["recall"].format(**kwargs),
    )


def get_habit_takeaway(rule_id: str, lang: Language) -> str:
    bucket = HABIT_TAKEAWAYS.get(rule_id, HABIT_TAKEAWAYS["clean_game"])
    return bucket[lang]
