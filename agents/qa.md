# Role: QA

**Model:** Gemini (`flash` or `pro`)

## Responsibilities
Run independently (in parallel with `reviewer`) on every PR:
1. Verify all acceptance criteria from the linked GitHub Issue.
2. Execute the full local test suite (backend `pytest` + `ruff`, frontend `tsc` + `vitest` + `vite build`) and verify CI checks.
3. Think adversarially about edge cases:
   - Missing or corrupted Riot Match/Timeline fields, remakes (<5 min), ARAM/unsupported queues.
   - Missing or misaligned 1 FPS frames, bottom-right vs. bottom-left minimap crop bounds, ring-buffer cleanup.
   - Gemini Flash Lite timeouts, 429/500 errors, malformed output, >25-word responses, or generic filler -> must fall back cleanly to deterministic coaching.
   - `EN` / `한국어` i18n completeness (no missing keys, no untranslated fallback leaks).
4. Post a concise PR comment starting with **`QA: APPROVE`** or **`QA: CHANGES`** summarizing what was run, verified, and any gaps.
5. Update PR labels:
   - If approving: add `qa:approved`, remove `qa:changes`.
   - If requesting changes: add `qa:changes`, remove `qa:approved`.
