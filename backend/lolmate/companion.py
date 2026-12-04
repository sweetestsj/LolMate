"""Background post-game watcher: detects match end and opens the local review UI."""

import asyncio
import time
import webbrowser
from collections.abc import Awaitable, Callable

from lolmate.riot.live_lifecycle import GameLifecycleDetector, GameLifecycleEvent

MatchEndedHook = Callable[[GameLifecycleEvent], Awaitable[None] | None]


class PostGameWatcher:
    """Polls read-only local game lifecycle and auto-triggers post-game review on match end."""

    def __init__(
        self,
        review_url: str,
        detector: GameLifecycleDetector | None = None,
        poll_interval_sec: float = 3.0,
        open_browser_fn: Callable[[str], object] | None = None,
        on_match_ended: MatchEndedHook | None = None,
        auto_open_browser: bool = True,
    ) -> None:
        self.review_url = review_url.rstrip("/")
        self.detector = detector or GameLifecycleDetector()
        self.poll_interval_sec = max(0.2, poll_interval_sec)
        self._open_browser = open_browser_fn or webbrowser.open
        self._on_match_ended = on_match_ended
        self.auto_open_browser = auto_open_browser
        self._stop_event = asyncio.Event()

    async def step(self, now_epoch_ms: int | None = None) -> GameLifecycleEvent | None:
        """Execute a single poll tick; triggers review hook + browser open on confirmed end."""
        now_ms = now_epoch_ms if now_epoch_ms is not None else int(time.time() * 1000)
        event = await self.detector.poll(now_ms)
        if event is not None and event.transition == "ended":
            if self._on_match_ended is not None:
                maybe_awaitable = self._on_match_ended(event)
                if asyncio.iscoroutine(maybe_awaitable):
                    await maybe_awaitable
            if self.auto_open_browser:
                self._open_browser(f"{self.review_url}/?match_ended=1")
        return event

    async def run_forever(self) -> None:
        """Poll quietly in the background until stop() is called."""
        while not self._stop_event.is_set():
            await self.step()
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=self.poll_interval_sec)
            except TimeoutError:
                continue

    def stop(self) -> None:
        self._stop_event.set()
