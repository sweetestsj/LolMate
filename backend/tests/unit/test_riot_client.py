"""Unit tests for official Riot Match-v5 + Timeline HTTP client using mocked transports."""

import asyncio

import httpx
import pytest

from lolmate.fixtures import DEMO_PUUID, load_fixture_pair
from lolmate.riot import RiotAPIError, RiotMatchClient, normalize_region


def test_normalize_region_mappings() -> None:
    assert normalize_region("KR") == "asia"
    assert normalize_region("na1") == "americas"
    assert normalize_region("EUW1") == "europe"
    assert normalize_region("oc1") == "sea"
    with pytest.raises(ValueError):
        normalize_region("invalid-region")


def test_riot_client_fetches_account_match_and_timeline_offline() -> None:
    match_fixture, timeline_fixture = load_fixture_pair("sample")

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("X-Riot-Token") == "RGAPI-test-key"
        path = request.url.path
        if path.startswith("/riot/account/v1/accounts/by-riot-id/"):
            return httpx.Response(200, json={"puuid": DEMO_PUUID})
        if path.endswith("/ids"):
            return httpx.Response(200, json=["KR_7419001234"])
        if path.endswith("/timeline"):
            return httpx.Response(200, json=timeline_fixture.model_dump())
        if path.endswith("/KR_7419001234"):
            return httpx.Response(200, json=match_fixture.model_dump())
        return httpx.Response(404, json={"status": {"message": "Not found"}})

    client = RiotMatchClient(
        api_key="RGAPI-test-key",
        region="KR",
        transport=httpx.MockTransport(handler),
    )

    async def _run() -> None:
        puuid = await client.get_puuid_by_riot_id("Hide on bush", "KR1")
        assert puuid == DEMO_PUUID
        ids = await client.get_recent_match_ids(puuid, count=5)
        assert ids == ["KR_7419001234"]
        match = await client.get_match(ids[0])
        assert match.metadata.matchId == "KR_7419001234"
        timeline = await client.get_timeline(ids[0])
        assert len(timeline.info.frames) == len(timeline_fixture.info.frames)

    asyncio.run(_run())


def test_riot_client_handles_missing_key_and_rate_limit() -> None:
    client_no_key = RiotMatchClient(api_key="", region="na1")
    with pytest.raises(RiotAPIError) as exc_info:
        asyncio.run(client_no_key.get_recent_match_ids("abc"))
    assert exc_info.value.status_code == 401

    def rate_limit_handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"status": {"message": "Rate limit exceeded"}})

    client_429 = RiotMatchClient(
        api_key="RGAPI-test-key",
        region="na1",
        transport=httpx.MockTransport(rate_limit_handler),
    )
    with pytest.raises(RiotAPIError) as exc_429:
        asyncio.run(client_429.get_recent_match_ids("abc"))
    assert exc_429.value.status_code == 429
