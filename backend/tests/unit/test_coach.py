"""Unit tests for M2 optional Gemini Flash Lite coach and deterministic fallback."""

import asyncio

import httpx

from lolmate.capture import render_synthetic_frame
from lolmate.coach import GeminiFlashLiteCoach, enrich_review_with_ai, validate_coaching_sentence
from lolmate.engine import analyze_match
from lolmate.fixtures import DEMO_PUUID, load_fixture_pair


def _gemini_ok_response(text: str) -> httpx.Response:
    return httpx.Response(
        200,
        json={"candidates": [{"content": {"parts": [{"text": text}]}}]},
    )


def test_validate_coaching_sentence_en_and_ko() -> None:
    assert (
        validate_coaching_sentence(
            "Reset 45s before Dragon and sweep river with your jungler.",
            lang="en",
        )
        is not None
    )
    assert (
        validate_coaching_sentence(
            "용 45초 전 귀환하고 정글과 강가 시야부터 장악하세요.",
            lang="ko",
        )
        is not None
    )
    # Wrong language rejected
    assert validate_coaching_sentence("Reset before Dragon.", lang="ko") is None
    assert validate_coaching_sentence("용 전에 귀환하세요.", lang="en") is None
    # Filler rejected
    assert validate_coaching_sentence("Great job! Push mid wave next time.", lang="en") is None
    # >25 words rejected
    too_long = " ".join(["word"] * 26)
    assert validate_coaching_sentence(too_long, lang="en") is None


def test_gemini_coach_enriches_only_selected_moments_with_mock_transport() -> None:
    match, timeline = load_fixture_pair("sample")
    review = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="en")
    call_count = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal call_count
        call_count += 1
        assert request.headers.get("x-goog-api-key") == "test-gemini-key"
        assert "gemini-flash-lite-latest:generateContent" in str(request.url)
        return _gemini_ok_response(
            "Crash mid wave first, then sweep bot river with Nautilus before Dragon."
        )

    coach = GeminiFlashLiteCoach(
        api_key="test-gemini-key",
        transport=httpx.MockTransport(handler),
    )
    frame_bytes = render_synthetic_frame("Dragon", "13:35", symbol="??")
    frames = {review.moments[0].id: frame_bytes}

    enriched = asyncio.run(enrich_review_with_ai(review, coach=coach, frames_by_moment_id=frames))
    assert call_count == len(review.moments)
    assert enriched.ai_used is True
    assert all(m.source == "gemini" for m in enriched.moments)


def test_gemini_coach_disabled_or_missing_key_uses_deterministic() -> None:
    match, timeline = load_fixture_pair("sample")
    review = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="ko")

    coach_off = GeminiFlashLiteCoach(api_key="test-key", enabled=False)
    coach_no_key = GeminiFlashLiteCoach(api_key="", enabled=True)

    res_off = asyncio.run(enrich_review_with_ai(review, coach=coach_off))
    res_no_key = asyncio.run(enrich_review_with_ai(review, coach=coach_no_key))

    assert res_off.ai_used is False
    assert all(m.source == "deterministic" for m in res_off.moments)
    assert res_no_key.ai_used is False
    assert all(m.source == "deterministic" for m in res_no_key.moments)
