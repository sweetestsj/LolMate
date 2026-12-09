# Running & Testing LoLMate on macOS (Mac mini) & Windows

## Fastest Start: `docker compose up` (Zero Python/Node Setup)
```bash
mkdir -p ~/projects && cd ~/projects
git clone https://github.com/sweetestsj/LolMate.git
cd LolMate
docker compose up
```
Then open **`http://localhost:8765`** in your browser (Demo Mode works immediately with zero `.env` or API keys; stop with `Ctrl+C` or `docker compose down`).

> **Host-native note:** Because Docker containers cannot access your macOS/Windows display server or League's localhost `127.0.0.1:2999` endpoint, use the native launcher below when testing live 1 FPS screen capture (`mss`) or automatic game-end detection.

## Native Start on macOS (`~/projects/LolMate`)
```bash
cd ~/projects/LolMate
./scripts/run_mac.sh
```
This installs the lightweight Python backend, builds the static React UI, starts the companion at **`http://127.0.0.1:8765`**, and opens your browser automatically in **Demo Mode**.

### Optional: Live Riot & Gemini Keys
```bash
cp .env.example .env
# Edit .env and set LOLMATE_RIOT_API_KEY and/or LOLMATE_GEMINI_API_KEY
```

## Quick Start on Windows (PowerShell)
```powershell
git clone https://github.com/sweetestsj/LolMate.git
cd LolMate
.\scripts\run_win.ps1
```

## Running Automated Tests Locally
```bash
# Backend (ruff + pytest)
cd ~/projects/LolMate/backend
.venv/bin/pip install -e ".[dev]"
.venv/bin/ruff check .
.venv/bin/pytest -v

# Frontend (tsc + vitest + vite build)
cd ~/projects/LolMate/frontend
npm ci
npx tsc --noEmit
npm test
npm run build
```

## Real-Machine / Live LoL Client Verification Checklist
Items verified in automated CI are marked `[x]`; items requiring your real Mac mini / Windows machine with the League client are marked `[ ]`:

- [x] Deterministic macro rule engine (0 ms, `??` / `?` / `✓`, perceived rank, EN/한국어, remake & ARAM guards)
- [x] Bounded 1 FPS 720p ring buffer eviction, timestamp alignment, minimap cropper (Right/Left), and post-review cleanup
- [x] Optional `gemini-flash-lite-latest` <= 25-word/zero-filler validator + automatic deterministic fallback
- [x] 2-minute between-queue Web UI (clickable timeline, full-screen frame + zoomed minimap, Active-Recall, EN/한국어)
- [x] Read-only `GameLifecycleDetector` (`IDLE -> IN_GAME -> GAME_ENDED`) via mocked local endpoint
- [ ] **macOS Screen Recording permission:** Grant Terminal/Python permission in *System Settings -> Privacy & Security -> Screen & System Audio Recording* to test live `mss` 1 FPS capture
- [ ] **Live LoL Client end-of-game detection:** Run a Practice Tool / Co-op vs. AI game and confirm `https://127.0.0.1:2999/liveclientdata/gamestats` transitions `IDLE -> IN_GAME -> GAME_ENDED`
- [ ] **Live Riot Match-v5 & Gemini Flash Lite call:** Test with a real `RGAPI-` key and `LOLMATE_GEMINI_API_KEY`
