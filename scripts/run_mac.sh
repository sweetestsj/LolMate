#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

echo "==> LoLMate macOS Launcher ($ROOT_DIR)"

if [ ! -d "$BACKEND_DIR/.venv" ]; then
  echo "==> Creating Python 3.12 virtualenv..."
  python3 -m venv "$BACKEND_DIR/.venv"
fi

echo "==> Installing backend dependencies..."
"$BACKEND_DIR/.venv/bin/pip" install -q -e "$BACKEND_DIR"

if [ ! -d "$FRONTEND_DIR/dist" ]; then
  echo "==> Building frontend static UI..."
  (cd "$FRONTEND_DIR" && npm ci && npm run build)
fi

echo "==> Starting LoLMate at http://127.0.0.1:8765 (Ctrl+C to stop)"
exec "$BACKEND_DIR/.venv/bin/lolmate" "$@"
