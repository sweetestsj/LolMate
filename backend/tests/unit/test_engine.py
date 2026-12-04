"""Unit tests for M1 deterministic macro rule engine and review API endpoints."""

from time import perf_counter

import pytest
from fastapi.testclient import TestClient

from lolmate.engine import analyze_match
from lolmate.fixtures import DEMO_PUUID, load_fixture_pair
from lolmate.i18n.coaching import HABIT_TAKEAWAYS, RULE_COPY
from lolmate.main import create_app


def test_analyze_sample_match_en_produces_5_to_8_moments() -> None:
    match, timeline = load_fixture_pair("sample")
    t0 = perf_counter()
    review = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="en")
    elapsed_ms = (perf_counter() - t0) * 1000

    assert elapsed_ms < 50.0
    assert review.match_id == "KR_7419001234"
    assert review.champion == "Ahri"
    assert review.role == "MID"
    assert review.win is True
    assert review.is_remake is False
    assert 5 <= len(review.moments) <= 8

    # Chronological ordering
    timestamps = [m.timestamp_ms for m in review.moments]
    assert timestamps == sorted(timestamps)

    # Contains all three categories: ??, ?, ✓
    symbols = {m.symbol for m in review.moments}
    assert "??" in symbols
    assert "?" in symbols
    assert "✓" in symbols

    # Perceived rank and main habit populated
    assert 5 <= review.perceived_rank.score <= 99
    assert review.perceived_rank.label
    assert review.main_habit_takeaway


def test_analyze_sample_match_ko_localized() -> None:
    match, timeline = load_fixture_pair("sample")
    review = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="ko")

    assert review.lang == "ko"
    assert 5 <= len(review.moments) <= 8
    assert "핵심 습관" in review.main_habit_takeaway
    # Verify Korean characters present in coaching tips
    for moment in review.moments:
        assert any("\uac00" <= ch <= "\ud7a3" for ch in moment.coaching_tip)


def test_remake_match_returns_clean_empty_moments() -> None:
    match, timeline = load_fixture_pair("remake")
    review_en = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="en")
    review_ko = analyze_match(match, timeline, puuid=DEMO_PUUID, lang="ko")

    assert review_en.is_remake is True
    assert review_en.moments == []
    assert "Remake" in review_en.main_habit_takeaway

    assert review_ko.is_remake is True
    assert review_ko.moments == []
    assert "다시하기" in review_ko.main_habit_takeaway


def test_unknown_puuid_raises_value_error() -> None:
    match, timeline = load_fixture_pair("sample")
    with pytest.raises(ValueError, match="not found"):
        analyze_match(match, timeline, puuid="non-existent-puuid", lang="en")


def test_demo_review_and_analyze_api_endpoints() -> None:
    client = TestClient(create_app())

    res_en = client.get("/api/demo/review", params={"lang": "en"})
    assert res_en.status_code == 200
    data_en = res_en.json()
    assert 5 <= len(data_en["moments"]) <= 8

    res_ko = client.get("/api/demo/review", params={"lang": "ko"})
    assert res_ko.status_code == 200
    assert res_ko.json()["lang"] == "ko"

    match, timeline = load_fixture_pair("sample")
    res_post = client.post(
        "/api/review/analyze",
        json={
            "match": match.model_dump(),
            "timeline": timeline.model_dump(),
            "puuid": DEMO_PUUID,
            "lang": "en",
        },
    )
    assert res_post.status_code == 200
    assert res_post.json()["match_id"] == "KR_7419001234"

    res_bad = client.post(
        "/api/review/analyze",
        json={
            "match": match.model_dump(),
            "timeline": timeline.model_dump(),
            "puuid": "missing-id",
            "lang": "en",
        },
    )
    assert res_bad.status_code == 400


def test_coaching_i18n_en_ko_rule_parity() -> None:
    for rule_id, langs in RULE_COPY.items():
        assert set(langs.keys()) == {"en", "ko"}, f"Missing language in {rule_id}"
        assert set(langs["en"].keys()) == {"title", "tip", "recall"}
        assert set(langs["ko"].keys()) == {"title", "tip", "recall"}

    for habit_id, langs in HABIT_TAKEAWAYS.items():
        assert set(langs.keys()) == {"en", "ko"}, f"Missing language in {habit_id}"
