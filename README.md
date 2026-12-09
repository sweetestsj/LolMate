# LoLMate

A 100% Riot-policy-safe, zero-bloat **Post-Game / Replay Point Coaching** companion for League of Legends (`EN` / `한국어`).

## Core Principles
- **Riot-safe by design:** Zero live PvP tactical alerts, zero memory reading, zero Overwolf bloat. Strictly post-game / replay coaching.
- **Deterministic first (0 ms):** Pulls Riot's official Match-v5 + Timeline API to pinpoint the **5–8 highest-leverage moments** — **Hard Blunder (`??`)**, **Soft Blunder (`?`)**, and **Best Play (`✓`)** — plus a **perceived rank/performance score** and **1-line main habit takeaway**.
- **Optional Gemini Flash Lite:** Pairs only those 5–8 moments with a locally captured 1 FPS 720p frame (auto-cleaned after review) for 1 crisp sentence (≤ 25 words, zero filler), with automatic offline deterministic fallback.
- **Bilingual from Day 1:** Full English (`EN`) and Korean (`한국어`) support across UI, deterministic rules, and AI prompts.

## Quick Start (`docker compose up`)
Zero local Python/Node setup required — runs the full review UI, deterministic macro engine, and Demo Mode at **`http://localhost:8765`**:
```bash
git clone https://github.com/sweetestsj/LolMate.git
cd LolMate
docker compose up
```
> **Note:** `docker compose up` works out-of-the-box without a `.env` file (Demo Mode). Copy `.env.example` to `.env` if you want to add Riot/Gemini API keys. For local 1 FPS desktop screen capture (`mss`) and League client `127.0.0.1:2999` end-of-game detection, run natively on macOS (`./scripts/run_mac.sh`) or Windows (`.\scripts\run_win.ps1`).

## Documentation
- [macOS & Windows Quick Start / Test Guide](docs/MACOS_WINDOWS_GUIDE.md)
- [Architecture](docs/architecture.md)
- [Testing Strategy](docs/TESTING.md)
- [Agent Swarm Protocol](agents/swarm.md)

## Local Development (Native)

### Backend (Python 3.12 + FastAPI)
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check .
pytest -q
uvicorn lolmate.main:app --reload --port 8765
```

### Frontend (React + TypeScript + Vite + Tailwind)
```bash
cd frontend
npm ci
npx tsc --noEmit
npm test
npm run dev
```
