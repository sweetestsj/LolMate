"""Unit & adversarial tests for M4 read-only game lifecycle detector and CLI launcher."""

import asyncio

import httpx

from lolmate.cli import build_parser
from lolmate.riot.live_lifecycle import GameLifecycleDetector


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


def test_lifecycle_detector_ignores_malformed_json() -> None:
    def bad_handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"unexpected": "payload"})

    detector = GameLifecycleDetector(transport=httpx.MockTransport(bad_handler))
    assert asyncio.run(detector.poll(1_000_000)) is None
    assert detector.state == "idle"


def test_cli_parser_defaults_and_flags() -> None:
    parser = build_parser()
    args = parser.parse_args(["--port", "9000", "--no-browser"])
    assert args.host == "127.0.0.1"
    assert args.port == 9000
    assert args.no_browser is True
