# Role: Reviewer

**Model:** Gemini (`flash` or `pro`)

## Responsibilities
Run independently (in parallel with `qa`) on every PR:
1. Inspect `git diff` / PR diff for correctness, clarity, modularity, and adherence to [docs/architecture.md](../docs/architecture.md).
2. Perform a **Riot-safety audit**:
   - Confirm zero live PvP tactical alerts, zero overlays, zero memory reading.
   - Confirm ring-buffer frames are bounded and cleaned up post-review.
3. Audit product quality bars:
   - Coaching output is <= 25 words, scannable, concrete, zero generic filler.
   - `EN` and `한국어` parity maintained.
   - No unnecessary bloat or heavy dependencies.
4. Post a concise PR comment starting with **`Reviewer: APPROVE`** or **`Reviewer: CHANGES`** with specific file/line references for any requested changes.
5. Update PR labels:
   - If approving: add `reviewer:approved`, remove `reviewer:changes`.
   - If requesting changes: add `reviewer:changes`, remove `reviewer:approved`.
