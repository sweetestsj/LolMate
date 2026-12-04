"""Lightweight CLI launcher for the LoLMate local companion."""

import argparse
import asyncio
import threading
import time
import webbrowser

import uvicorn

from lolmate.companion import PostGameWatcher
from lolmate.config import settings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lolmate",
        description="LoLMate — 100% Riot-policy-safe post-game League of Legends coach.",
    )
    parser.add_argument("--host", default=settings.host, help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=settings.port, help="Bind port (default: 8765)")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not automatically open the review UI in the default browser.",
    )
    parser.add_argument(
        "--no-watch",
        action="store_true",
        help="Disable background read-only game-end auto-detection.",
    )
    return parser


def browser_url_for(host: str, port: int) -> str:
    """Return a localhost browser URL even when bound to 0.0.0.0 or ::."""
    display_host = "127.0.0.1" if host in {"0.0.0.0", "::"} else host
    return f"http://{display_host}:{port}"


def _open_browser_delayed(url: str, delay_sec: float = 1.2) -> None:
    time.sleep(delay_sec)
    webbrowser.open(url)


def _start_watcher_thread(watcher: PostGameWatcher) -> threading.Thread:
    def _runner() -> None:
        asyncio.run(watcher.run_forever())

    thread = threading.Thread(target=_runner, name="lolmate-game-watcher", daemon=True)
    thread.start()
    return thread


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    url = browser_url_for(args.host, args.port)
    print(f"LoLMate (Post-Game Only • Zero Live Alerts) running at {url}")

    watcher: PostGameWatcher | None = None
    if not args.no_watch:
        watcher = PostGameWatcher(
            review_url=url,
            auto_open_browser=not args.no_browser,
        )
        _start_watcher_thread(watcher)

    if not args.no_browser:
        threading.Thread(target=_open_browser_delayed, args=(url,), daemon=True).start()

    try:
        uvicorn.run("lolmate.main:app", host=args.host, port=args.port, log_level="info")
    finally:
        if watcher is not None:
            watcher.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
