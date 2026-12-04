"""Optional Gemini Flash Lite coaching client with strict <=25-word validation and fallback."""

from lolmate.coach.gemini import (
    GeminiFlashLiteCoach,
    build_coaching_prompt,
    enrich_review_with_ai,
    validate_coaching_sentence,
)

__all__ = [
    "GeminiFlashLiteCoach",
    "build_coaching_prompt",
    "enrich_review_with_ai",
    "validate_coaching_sentence",
]
