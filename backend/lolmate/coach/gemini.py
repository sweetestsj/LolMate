"""Optional Gemini Flash Lite (gemini-flash-lite-latest) vision+stats coach with strict fallback."""

import asyncio
import base64
import re

import httpx

from lolmate.config import Language
from lolmate.engine.models import CoachingMoment, MatchReview

MAX_COACHING_WORDS = 25

_BANNED_FILLER_SUBSTRINGS: tuple[str, ...] = (
    "as an ai",
    "great job",
    "good job",
    "remember to",
    "in this screenshot",
    "in this clip",
    "here is a tip",
    "here's a tip",
    "overall,",
    "좋은 질문",
    "전반적으로",
    "스크린샷에서",
    "잘하셨습니다",
)


def _has_korean(text: str) -> bool:
    return any("\uac00" <= ch <= "\ud7a3" for ch in text)


def validate_coaching_sentence(text: str, lang: Language) -> str | None:
    """Validate AI output: 1 crisp sentence, <= 25 words, zero generic filler, right language."""
    cleaned = re.sub(r"\s+", " ", text or "").strip().strip('"').strip("'")
    if not cleaned:
        return None

    # Strip leading bullet/markdown prefixes if any slipped through
    cleaned = re.sub(r"^[-*•]\s*", "", cleaned).strip()
    if not cleaned or "\n" in cleaned:
        return None

    words = cleaned.split()
    if len(words) < 3 or len(words) > MAX_COACHING_WORDS:
        return None

    lower = cleaned.lower()
    if any(banned in lower for banned in _BANNED_FILLER_SUBSTRINGS):
        return None

    if lang == "ko" and not _has_korean(cleaned):
        return None
    if lang == "en" and _has_korean(cleaned):
        return None

    return cleaned


def build_coaching_prompt(moment: CoachingMoment, champion: str, role: str, lang: Language) -> str:
    """Build concise EN or KO vision+stats prompt for a single high-leverage moment."""
    snap = moment.stats_snapshot
    stats_line = (
        f"Champion={champion}, Role={role}, Time={moment.timestamp_label}, "
        f"Type={moment.symbol} ({moment.rule_id}), GoldDiff={snap.gold_diff:+d}, "
        f"UnspentGold={snap.unspent_gold}, CS={snap.cs}, Level={snap.level}, "
        f"Objective={snap.objective or 'None'}"
    )
    if lang == "ko":
        return (
            "너는 리그 오브 레전드 챌린저 매크로 코치다. 첨부된 화면(미니맵·라인·체력·골드)과 "
            "통계를 보고 정확히 한 문장(공백 기준 25단어 이하)으로 핵심 운영 피드백만 써라. "
            "인사말·서론·칭찬·마크다운 금지.\n"
            f"상황: {stats_line}\n"
            f"기본 규칙 요약: {moment.coaching_tip}"
        )
    return (
        "You are a Challenger League of Legends macro coach. Inspect the attached frame "
        "(minimap, wave state, HP, gold) and stats, then write exactly ONE concrete sentence "
        "(<= 25 words) explaining the best macro/lane play. "
        "No intros, filler, praise, or markdown.\n"
        f"Context: {stats_line}\n"
        f"Deterministic baseline: {moment.coaching_tip}"
    )


class GeminiFlashLiteCoach:
    """Minimal httpx client for gemini-flash-lite-latest with automatic deterministic fallback."""

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-flash-lite-latest",
        enabled: bool = True,
        timeout_sec: float = 8.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.api_key = api_key.strip()
        self.model = model.strip() or "gemini-flash-lite-latest"
        self.enabled = enabled
        self.timeout_sec = timeout_sec
        self._transport = transport

    @property
    def is_available(self) -> bool:
        return self.enabled and bool(self.api_key)

    async def coach_moment(
        self,
        moment: CoachingMoment,
        champion: str,
        role: str,
        lang: Language,
        frame_jpeg: bytes | None = None,
    ) -> tuple[str, bool]:
        """Return (coaching_tip, used_ai). Never raises; falls back cleanly to deterministic tip."""
        if not self.is_available:
            return moment.coaching_tip, False

        prompt = build_coaching_prompt(moment, champion=champion, role=role, lang=lang)
        parts: list[dict[str, object]] = [{"text": prompt}]
        if frame_jpeg:
            parts.append(
                {
                    "inline_data": {
                        "mime_type": "image/jpeg",
                        "data": base64.b64encode(frame_jpeg).decode("ascii"),
                    }
                }
            )

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        )
        body = {
            "contents": [{"parts": parts}],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 64,
            },
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout_sec,
                transport=self._transport,
            ) as client:
                response = await client.post(
                    url,
                    headers={"x-goog-api-key": self.api_key},
                    json=body,
                )
            if response.status_code != 200:
                return moment.coaching_tip, False

            payload = response.json()
            candidates = payload.get("candidates")
            if not isinstance(candidates, list) or not candidates:
                return moment.coaching_tip, False

            content_parts = candidates[0].get("content", {}).get("parts", [])
            raw_text = " ".join(
                str(p.get("text", "")) for p in content_parts if isinstance(p, dict)
            )
            validated = validate_coaching_sentence(raw_text, lang=lang)
            if validated is None:
                return moment.coaching_tip, False
            return validated, True
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            return moment.coaching_tip, False


async def enrich_review_with_ai(
    review: MatchReview,
    coach: GeminiFlashLiteCoach,
    frames_by_moment_id: dict[str, bytes] | None = None,
    max_concurrency: int = 4,
) -> MatchReview:
    """Enrich ONLY the 5-8 selected moments with optional Gemini Flash Lite; safe fallback."""
    if not review.moments or not coach.is_available:
        return review

    frame_map = frames_by_moment_id or {}
    sem = asyncio.Semaphore(max(1, max_concurrency))

    async def _process(moment: CoachingMoment) -> CoachingMoment:
        async with sem:
            tip, used_ai = await coach.coach_moment(
                moment=moment,
                champion=review.champion,
                role=review.role,
                lang=review.lang,
                frame_jpeg=frame_map.get(moment.id),
            )
            return moment.model_copy(
                update={
                    "coaching_tip": tip,
                    "source": "gemini" if used_ai else "deterministic",
                }
            )

    updated_moments = await asyncio.gather(*(_process(m) for m in review.moments))
    any_ai = any(m.source == "gemini" for m in updated_moments)
    return review.model_copy(update={"moments": list(updated_moments), "ai_used": any_ai})
