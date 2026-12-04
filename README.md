# LoLMate

A 100% Riot-policy-safe, zero-bloat **Post-Game / Replay Point Coaching** companion for League of Legends (`EN` / `한국어`).

## Core Principles
- **Riot-safe by design:** Zero live PvP tactical alerts, zero memory reading, zero Overwolf bloat. Strictly post-game / replay coaching.
- **Deterministic first (0 ms):** Pulls Riot's official Match-v5 + Timeline API to pinpoint the **5–8 highest-leverage moments** — **Hard Blunder (`??`)**, **Soft Blunder (`?`)**, and **Best Play (`✓`)** — plus a **perceived rank/performance score** and **1-line main habit takeaway**.
- **Optional Gemini Flash Lite:** Pairs only those 5–8 moments with a locally captured 1 FPS 720p frame (auto-cleaned after review) for 1 crisp sentence (≤ 25 words, zero filler), with automatic offline deterministic fallback.
- **Bilingual from Day 1:** Full English (`EN`) and Korean (`한국어`) support across UI, deterministic rules, and AI prompts.

## Documentation
- [macOS & Windows Quick Start / Test Guide](docs/MACOS_WINDOWS_GUIDE.md)
- [Architecture](docs/architecture.md)
- [Testing Strategy](docs/TESTING.md)
- [Agent Swarm Protocol](agents/swarm.md)

## Local Development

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
