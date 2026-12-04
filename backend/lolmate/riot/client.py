"""Official Riot Account-v1 and Match-v5 + Timeline HTTP client (post-game only)."""

from typing import Literal
from urllib.parse import quote

import httpx

from lolmate.riot.models import MatchData, TimelineData

RegionalRouting = Literal["americas", "asia", "europe", "sea"]

_PLATFORM_TO_REGION: dict[str, RegionalRouting] = {
    "na1": "americas",
    "br1": "americas",
    "la1": "americas",
    "la2": "americas",
    "kr": "asia",
    "jp1": "asia",
    "euw1": "europe",
    "eun1": "europe",
    "tr1": "europe",
    "ru": "europe",
    "oc1": "sea",
    "ph2": "sea",
    "sg2": "sea",
    "th2": "sea",
    "tw2": "sea",
    "vn2": "sea",
    "americas": "americas",
    "asia": "asia",
    "europe": "europe",
    "sea": "sea",
}


class RiotAPIError(RuntimeError):
    """Raised when Riot API returns an error or network failure."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


def normalize_region(region_or_platform: str) -> RegionalRouting:
    """Normalize a Riot platform (e.g., KR, NA1, EUW1) to regional routing."""
    key = region_or_platform.strip().lower()
    if key not in _PLATFORM_TO_REGION:
        raise ValueError(f"Unsupported Riot region/platform: {region_or_platform}")
    return _PLATFORM_TO_REGION[key]


class RiotMatchClient:
    """Post-game Riot Match-v5 + Timeline client. Zero live-game endpoints."""

    def __init__(
        self,
        api_key: str,
        region: str = "americas",
        timeout_sec: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.api_key = api_key.strip()
        self.region: RegionalRouting = normalize_region(region)
        self.timeout_sec = timeout_sec
        self._transport = transport

    @property
    def base_url(self) -> str:
        return f"https://{self.region}.api.riotgames.com"

    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            raise RiotAPIError("Riot API key is not configured.", status_code=401)
        return {"X-Riot-Token": self.api_key}

    async def _get_json(self, path: str, params: dict[str, int | str] | None = None) -> object:
        url = f"{self.base_url}{path}"
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout_sec,
                transport=self._transport,
            ) as client:
                response = await client.get(url, headers=self._headers(), params=params)
        except httpx.HTTPError as exc:
            raise RiotAPIError(f"Riot API network error: {exc}") from exc

        if response.status_code == 429:
            raise RiotAPIError("Riot API rate limit exceeded (429).", status_code=429)
        if response.status_code >= 400:
            raise RiotAPIError(
                f"Riot API error {response.status_code} on {path}",
                status_code=response.status_code,
            )
        return response.json()

    async def get_puuid_by_riot_id(self, game_name: str, tag_line: str) -> str:
        path = (
            f"/riot/account/v1/accounts/by-riot-id/"
            f"{quote(game_name, safe='')}/{quote(tag_line, safe='')}"
        )
        data = await self._get_json(path)
        if not isinstance(data, dict) or not data.get("puuid"):
            raise RiotAPIError("Riot Account-v1 response missing puuid.")
        return str(data["puuid"])

    async def get_recent_match_ids(self, puuid: str, count: int = 5) -> list[str]:
        safe_count = max(1, min(count, 20))
        path = f"/lol/match/v5/matches/by-puuid/{quote(puuid, safe='')}/ids"
        data = await self._get_json(path, params={"count": safe_count})
        if not isinstance(data, list):
            raise RiotAPIError("Unexpected match IDs response format.")
        return [str(mid) for mid in data]

    async def get_match(self, match_id: str) -> MatchData:
        path = f"/lol/match/v5/matches/{quote(match_id, safe='')}"
        data = await self._get_json(path)
        return MatchData.model_validate(data)

    async def get_timeline(self, match_id: str) -> TimelineData:
        path = f"/lol/match/v5/matches/{quote(match_id, safe='')}/timeline"
        data = await self._get_json(path)
        return TimelineData.model_validate(data)
