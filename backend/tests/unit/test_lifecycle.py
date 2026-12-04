"""Unit & adversarial tests for M4 read-only game lifecycle detector, PostGameWatcher, and CLI."""

import asyncio

import httpx

from lolmate.cli import browser_url_for, build_parser
from lolmate.companion import PostGameWatcher
from lolmate.riot.live_lifecycle import GameLifecycleDetector, GameLifecycleEvent


def test_lifecycle_detector_idle_to_in_game_to_ended() -> None:
    responses: list[httpx.Response | Exception] = [
        httpx.ConnectError("connection refused"),  # idle
        httpx.Response(200, json={"gameTime": 12.5}),  # started!
        httpx.Response(200, json={"gameTime": 45.0}),  # still in_game (no event)
        httpx.ConnectError("connection refused"),  # miss 1 (not confirmed yet)
        httpx.ConnectError("connection refused"),  # miss 2 -> ended!
        httpx.ConnectError("connection refused"),  # stays idle (no duplicate end)
    ]
    idx = 0

    def handler(_: httpx.Request) -> httpx.Response:
        nonlocal idx
        item = responses[idx]
        idx += 1
        if isinstance(item, Exception):
            raise item
        return item

    detector = GameLifecycleDetector(
        end_confirm_misses=2,
        transport=httpx.MockTransport(handler),
    )

    async def _run() -> None:
        assert await detector.poll(1_000_000) is None
        assert detector.state == "idle"

        ev_start = await detector.poll(1_012_500)
        assert ev_start is not None
        assert ev_start.transition == "started"
        assert ev_start.game_start_epoch_ms == 1_000_000
        assert detector.state == "in_game"

        assert await detector.poll(1_045_000) is None
        assert await detector.poll(1_100_000) is None  # first miss
        assert detector.state == "in_game"

        ev_end = await detector.poll(1_102_000)  # second miss confirms game end
        assert ev_end is not None
        assert ev_end.transition == "ended"
        assert ev_end.game_start_epoch_ms == 1_000_000
        assert ev_end.game_end_epoch_ms == 1_102_000
        assert detector.state == "idle"

        # No duplicate end event
        assert await detector.poll(1_105_000) is None

    asyncio.run(_run())


def test_lifecycle_detector_rejects_malformed_and_non_finite_game_time() -> None:
    payloads = [
        {"unexpected": "payload"},
        {"gameTime": "inf"},
        {"gameTime": "nan"},
        {"gameTime": "-inf"},
    ]
    for body in payloads:
        detector = GameLifecycleDetector(
            transport=httpx.MockTransport(lambda _, b=body: httpx.Response(200, json=b))
        )
        assert asyncio.run(detector.poll(1_000_000)) is None
        assert detector.state == "idle"


def test_post_game_watcher_opens_browser_and_runs_hook_on_match_end() -> None:
    responses: list[httpx.Response | Exception] = [
        httpx.Response(200, json={"gameTime": 10.0}),
        httpx.ConnectError("game ended"),
    ]
    idx = 0

    def handler(_: httpx.Request) -> httpx.Response:
        nonlocal idx
        item = responses[idx]
        idx += 1
        if isinstance(item, Exception):
            raise item
        return item

    opened_urls: list[str] = []
    ended_events: list[GameLifecycleEvent] = []

    async def on_ended(event: GameLifecycleEvent) -> None:
        ended_events.append(event)

    watcher = PostGameWatcher(
        review_url="http://127.0.0.1:8765",
        detector=GameLifecycleDetector(
            end_confirm_misses=1,
            transport=httpx.MockTransport(handler),
        ),
        open_browser_fn=opened_urls.append,
        on_match_ended=on_ended,
        auto_open_browser=True,
    )

    async def _run() -> None:
        ev1 = await watcher.step(now_epoch_ms=2_000_000)
        assert ev1 is not None and ev1.transition == "started"
        assert opened_urls == []
        assert ended_events == []

        ev2 = await watcher.step(now_epoch_ms=2_100_000)
        assert ev2 is not None and ev2.transition == "ended"
        assert len(ended_events) == 1
        assert opened_urls == ["http://127.0.0.1:8765/?match_ended=1"]

    asyncio.run(_run())


def test_cli_parser_defaults_and_browser_url_normalization() -> None:
    parser = build_parser()
    args = parser.parse_args(["--port", "9000", "--no-browser", "--no-watch"])
    assert args.host == "127.0.0.1"
    assert args.port == 9000
    assert args.no_browser is True
    assert args.no_watch is True
    assert browser_url_for("0.0.0.0", 8765) == "http://127.0.0.1:8765"
    assert browser_url_for("127.0.0.1", 9000) == "http://127.0.0.1:9000"
