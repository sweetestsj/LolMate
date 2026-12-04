# LoLMate Testing Strategy

LoLMate's test suite is designed to run in **seconds** in CI with **zero live API keys** and **zero live League of Legends client**.

## 1. Test Layers

### Backend (`backend/tests/`)
- **Unit tests (`tests/unit/`):**
  - FastAPI endpoints, config defaults, i18n key parity (`en` vs. `ko`).
  - *(M1+)* Deterministic macro rule engine against mocked Riot Match-v5 + Timeline JSON fixtures (`tests/fixtures/`).
  - *(M2+)* Ring-buffer cap/cleanup, timestamp alignment, minimap cropper (bottom-right & bottom-left) against synthetic 720p frames.
- **Adversarial QA tests (`tests/qa/`):**
  - Malformed/incomplete Riot JSONs, short remakes (<5 min), missing frames, disk-bound stress tests.
  - Gemini Flash Lite failure modes: timeouts, HTTP 429/500, empty output, >25-word output, generic filler -> must fall back cleanly to deterministic coaching in the requested language.
  - Word-count & language guards across all EN and 한국어 coaching outputs.

### Frontend (`frontend/src/**/*.test.tsx`)
- Vitest + React Testing Library component tests covering:
  - `EN` / `한국어` language toggle and rendering parity.
  - *(M3+)* Clickable timeline (`??` red, `?` amber, `✓` green), frame + minimap inset, active-recall reveal toggle, and offline fixture demo mode.

## 2. Running Checks Locally

### Backend
```bash
cd backend
pip install -e ".[dev]"
ruff check .
pytest -q
```

### Frontend
```bash
cd frontend
npm ci
npx tsc --noEmit
npm test
npm run build
```

## 3. Automated vs. Real-Machine Verification
Automated CI verifies all deterministic logic, API contracts, fallback behavior, i18n parity, and UI rendering. Real-machine verification on macOS/Windows (screen-recording permissions, actual 1 FPS capture overhead during a live match, and Live Client Data game-end detection) is tracked explicitly in PR descriptions and Milestone M4.
