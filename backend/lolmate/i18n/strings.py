"""Day-1 English (EN) and Korean (한국어) strings for LoLMate backend."""

from lolmate.config import Language

STRINGS: dict[Language, dict[str, str]] = {
    "en": {
        "app_tagline": "Post-game League of Legends point coaching. Zero live alerts.",
        "status_ready": "LoLMate companion ready for post-game review.",
        "moment_hard_blunder": "Hard Blunder",
        "moment_soft_blunder": "Soft Blunder",
        "moment_best_play": "Best Play",
    },
    "ko": {
        "app_tagline": "실시간 알림 없는 게임 후 리그 오브 레전드 포인트 코칭.",
        "status_ready": "LoLMate 컴패니언이 게임 후 복기 준비를 마쳤습니다.",
        "moment_hard_blunder": "치명적 실수",
        "moment_soft_blunder": "아쉬운 판단",
        "moment_best_play": "베스트 플레이",
    },
}


def get_text(key: str, lang: Language = "en") -> str:
    """Return localized string for the requested language with safe EN fallback."""
    bucket = STRINGS.get(lang, STRINGS["en"])
    return bucket.get(key, STRINGS["en"].get(key, key))
