"""Adversarial QA tests for M2 ring buffer, minimap cropper, and Gemini fallback guards."""

import asyncio
from pathlib import Path

import httpx
import pytest

from lolmate.capture import FrameRingBuffer, crop_minimap
from lolmate.coach import GeminiFlashLiteCoach, enrich_review_with_ai
from lolmate.engine import analyze_match
from lolmate.fixtures import DEMO_PUUID, load_fixture_pair


def test_gemini_falls_back_cleanly_on_timeout_429_500_and_bad_output() -> None:
    match, timeline = load_fixture_pair("sample")
    review_en = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="en")
    review_ko = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="ko")

    def timeout_handler(_: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out")

    def err_429_handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": "rate limit"})

    def err_500_handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="Internal error")

    def verbose_filler_handler(_: httpx.Request) -> httpx.Response:
        long_text = "Great job! In this screenshot you should remember to " + " ".join(
            ["ward"] * 30
        )
        return httpx.Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": long_text}]}}]},
        )

    def wrong_lang_handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {"content": {"parts": [{"text": "Reset before Dragon with teammates."}]}}
                ]
            },
        )

    for handler in (timeout_handler, err_429_handler, err_500_handler, verbose_filler_handler):
        coach = GeminiFlashLiteCoach(api_key="k", transport=httpx.MockTransport(handler))
        res = asyncio.run(enrich_review_with_ai(review_en, coach=coach))
        assert res.ai_used is False
        assert all(m.source == "deterministic" for m in res.moments)
        assert [m.coaching_tip for m in res.moments] == [
            m.coaching_tip for m in review_en.moments
        ]

    # Korean review rejects English AI response and falls back to Korean deterministic tips
    coach_wrong_lang = GeminiFlashLiteCoach(
        api_key="k",
        transport=httpx.MockTransport(wrong_lang_handler),
    )
    res_ko = asyncio.run(enrich_review_with_ai(review_ko, coach=coach_wrong_lang))
    assert res_ko.ai_used is False
    assert all(m.source == "deterministic" for m in res_ko.moments)
    for m in res_ko.moments:
        assert any("\uac00" <= ch <= "\ud7a3" for ch in m.coaching_tip)


def test_minimap_crop_rejects_empty_and_corrupt_bytes() -> None:
    from PIL import UnidentifiedImageError

    with pytest.raises(ValueError):
        crop_minimap(b"")
    with pytest.raises(UnidentifiedImageError):
        crop_minimap(b"not-a-valid-jpeg")


def test_ring_buffer_handles_deleted_file_on_disk_gracefully(tmp_path: Path) -> None:
    buf = FrameRingBuffer(storage_dir=tmp_path / "deleted", max_frames=5)
    entry = buf.push_frame(1_000_000, b"fake-bytes")
    entry.path.unlink()
    assert buf.find_nearest_frame(0, game_start_epoch_ms=1_000_000) is None
    assert buf.cleanup() == 0
