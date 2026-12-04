"""Lightweight CLI launcher for the LoLMate local companion."""

import argparse
import threading
import time
import webbrowser

import uvicorn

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
    return parser


def _open_browser_delayed(url: str, delay_sec: float = 1.2) -> None:
    time.sleep(delay_sec)
    webbrowser.open(url)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    url = f"http://{args.host}:{args.port}"
    print(f"LoLMate (Post-Game Only • Zero Live Alerts) running at {url}")
    if not args.no_browser:
        threading.Thread(target=_open_browser_delayed, args=(url,), daemon=True).start()
    uvicorn.run("lolmate.main:app", host=args.host, port=args.port, log_level="info")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
