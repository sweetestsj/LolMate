"""Read-only local Live Client Data lifecycle detector (start/end timestamps ONLY).

Riot-Policy Safety Guarantee:
- Uses ONLY Riot's official local read-only endpoint (`127.0.0.1:2999/liveclientdata/gamestats`).
- Reads ONLY whether a match is active and its elapsed `gameTime` to compute start/end epochs.
- NEVER emits live PvP tactical alerts, timers, overlays, or opponent information.
- NEVER reads process memory or injects into the League client.
"""

import math
from dataclasses import dataclass
from typing import Literal

import httpx

LIVE_GAMESTATS_URL = "https://127.0.0.1:2999/liveclientdata/gamestats"

LifecycleState = Literal["idle", "in_game"]
LifecycleTransition = Literal["started", "ended"]


@dataclass(frozen=True)
class GameLifecycleEvent:
    transition: LifecycleTransition
    game_start_epoch_ms: int
    game_end_epoch_ms: int | None = None


class GameLifecycleDetector:
    """Pure state machine detecting local match start and end timestamps (read-only)."""

    def __init__(
        self,
        timeout_sec: float = 1.0,
        end_confirm_misses: int = 2,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.timeout_sec = timeout_sec
        self.end_confirm_misses = max(1, end_confirm_misses)
        self._transport = transport
        self.state: LifecycleState = "idle"
        self.game_start_epoch_ms: int | None = None
        self._consecutive_misses: int = 0

    async def _probe_game_time_sec(self) -> float | None:
        """Return elapsed gameTime in seconds if a local match is active, else None."""
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout_sec,
                verify=False,  # Riot Live Client Data uses a local self-signed cert on 127.0.0.1
                transport=self._transport,
            ) as client:
                response = await client.get(LIVE_GAMESTATS_URL)
            if response.status_code != 200:
                return None
            payload = response.json()
            if not isinstance(payload, dict) or "gameTime" not in payload:
                return None
            game_time = float(payload["gameTime"])
            if not math.isfinite(game_time):
                return None
            return max(0.0, game_time)
        except (httpx.HTTPError, ValueError, TypeError):
            return None

    async def poll(self, now_epoch_ms: int) -> GameLifecycleEvent | None:
        """Poll local endpoint once and emit a transition event on start or confirmed end."""
        game_time_sec = await self._probe_game_time_sec()

        if game_time_sec is not None:
            self._consecutive_misses = 0
            if self.state == "idle":
                self.state = "in_game"
                self.game_start_epoch_ms = now_epoch_ms - int(game_time_sec * 1000)
                return GameLifecycleEvent(
                    transition="started",
                    game_start_epoch_ms=self.game_start_epoch_ms,
                )
            return None

        # Endpoint unreachable -> either idle or match has ended
        if self.state == "in_game":
            self._consecutive_misses += 1
            if self._consecutive_misses >= self.end_confirm_misses:
                start_ms = self.game_start_epoch_ms or now_epoch_ms
                self.state = "idle"
                self.game_start_epoch_ms = None
                self._consecutive_misses = 0
                return GameLifecycleEvent(
                    transition="ended",
                    game_start_epoch_ms=start_ms,
                    game_end_epoch_ms=now_epoch_ms,
                )
        return None
