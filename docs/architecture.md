# LoLMate Architecture

LoLMate is a 100% Riot-policy-safe, zero-bloat **Post-Game / Replay Point Coaching** companion for League of Legends, supporting English (`EN`, default) and Korean (`한국어`) from Day 1.

## 1. Riot-Policy Safety Boundaries (Non-Negotiable)
- **Strictly post-game / replay:** Never display live PvP tactical alerts, jungle/summoner timers, win-probability overlays, or mid-match coaching.
- **Zero memory reading / injection:** Never read League process memory or hook DirectX/Metal.
- **Official data only:**
  - Post-game match data via Riot's official **Match-v5 + Timeline API**.
  - Local game start/end lifecycle detection (M4) via Riot's official read-only **Live Client Data API** (`https://127.0.0.1:2999/liveclientdata/allgamedata`) used *strictly* to detect match start/end timestamps—never for live tactical output.
- **Bounded local capture:** During a match, LoLMate silently records a 1 FPS compressed 720p full-screen JPEG ring buffer locally (strictly capped in duration/disk size) and auto-cleans frames after review.

## 2. High-Level Data Flow

```text
[During Match: Zero UI / Zero Alerts]
  Local Screen (1 FPS, 720p JPEG) ---> Bounded Local Ring Buffer (.lolmate/frames/)

[Right After Game End]
  Riot Match-v5 + Timeline API ---> Deterministic Macro Rule Engine (0 ms)
                                         │
                                         ├─ Perceived Rank / Performance Score
                                         ├─ 1-line Main Habit Takeaway (EN / 한국어)
                                         └─ 5–8 Highest-Leverage Moments (?? / ? / ✓)
                                                  │
                              Pair ONLY those 5–8 moments with 1 FPS frame + minimap crop
                                                  │
                                  ┌───────────────┴───────────────┐
                                  ▼                               ▼
                 Optional Gemini Flash Lite               Deterministic Offline
                 (gemini-flash-lite-latest)               Coaching Templates
                 <= 25 words, zero filler                 (EN / 한국어, 0 ms)
                                  │                               │
                                  └───────────────┬───────────────┘
                                                  ▼
                         FastAPI Local Server (127.0.0.1:8765) + Static React UI
                                  │
                                  ▼
                         2-Minute Between-Queue Review UX (EN / 한국어)
                         - Rank badge + 1-line habit takeaway
                         - Clickable color-coded timeline (?? red / ? amber / ✓ green)
                         - Full-screen 720p frame + zoomed minimap inset
                         - Optional Active-Recall toggle ("What's the best play here?" -> reveal)
```

## 3. Repository Modules

### Backend (`backend/lolmate/`)
- `main.py` — FastAPI app, REST API router, and static frontend mount.
- `config.py` — Typed settings (`pydantic-settings`): Riot API key, optional Gemini API key, language (`en` | `ko`), minimap side (`right` | `left`), ring-buffer limits.
- `capture/` *(M2)* — 1 FPS 720p JPEG ring buffer (`mss` + `Pillow`), timestamp alignment, minimap cropper, post-review auto-cleanup.
- `riot/` *(M1, M4)* — Match-v5 + Timeline HTTP client (`httpx`) and read-only game-end detector.
- `engine/` *(M1)* — 0 ms deterministic macro rule engine outputting 5–8 moments (`??` Hard Blunder, `?` Soft Blunder, `✓` Best Play), perceived rank, and main habit takeaway.
- `coach/` *(M2)* — Optional `gemini-flash-lite-latest` client strictly for the 5–8 moments with hard <= 25-word / zero-filler validation and automatic fallback to deterministic coaching.
- `i18n/` — English (`en`) and Korean (`ko`) coaching templates, UI metadata, and AI prompt strings.

### Frontend (`frontend/src/`)
- React + TypeScript + Vite + Tailwind CSS compiled into static assets served by FastAPI.
- Day-1 `EN` / `한국어` toggle persisted in `localStorage` and passed to backend endpoints.
- Demo/fixture mode so the full review UX works offline without a live League match.

## 4. Milestones
- **M0:** Repo foundation, checked-in `agents/`, docs, GitHub labels/issues, green backend + frontend CI skeleton.
- **M1:** Riot Match-v5/Timeline pipeline + 0 ms deterministic macro engine (`??`/`?`/`✓`, perceived rank, EN/KO).
- **M2:** 1 FPS 720p ring buffer, frame alignment + minimap cropper, optional Gemini Flash Lite coach + deterministic fallback.
- **M3:** 2-minute between-queue review Web UI (clickable timeline, frame + minimap inset, active-recall, EN/한국어).
- **M4:** Lightweight tray companion, read-only game-end auto-trigger, macOS/Windows run scripts & verification checklist.
