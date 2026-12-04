# LoLMate Agent Swarm Protocol

LoLMate uses a structured multi-agent workflow modeled after `sweetestsj/chessmate`. Every role definition is checked into `agents/` so behavior is reproducible and auditable.

## Core Rules
1. **Gemini-only subagents:** Use Gemini models (`pro` / `flash`) for all subagents. Do not consume Claude quota.
2. **Riot-policy safety first:** Zero live PvP tactical alerts, zero memory reading, zero Overwolf bloat. Strictly post-game / replay coaching. Any code touching game detection or Riot APIs must pass a Riot-safety review.
3. **Issue -> Branch -> Draft PR -> Parallel Gates:**
   - Every task maps to a GitHub Issue.
   - `dev` creates a feature branch, pushes early, and opens a **Draft PR** linking the issue (`Closes #<n>`).
   - Once local checks pass, `reviewer` and `qa` run **independently in parallel** against the PR.
   - `reviewer` posts `Reviewer: APPROVE` or `Reviewer: CHANGES` and sets `reviewer:approved` or `reviewer:changes` (removing the opposite label).
   - `qa` posts `QA: APPROVE` or `QA: CHANGES` and sets `qa:approved` or `qa:changes` (removing the opposite label).
   - `dev` iterates on any requested changes until **both** `reviewer:approved` and `qa:approved` are set AND GitHub Actions CI is green.
4. **Human-on-the-loop / Merger Gate:** Never merge PRs without explicit human approval *unless* the human has authorized the `merger` agent for the milestone. Even when authorized, `merger` may merge ONLY after `reviewer:approved`, `qa:approved`, and green GitHub Actions CI.
5. **Fast, deterministic CI:** Tests run in seconds against mocked Riot Match-v5/Timeline JSON fixtures and synthetic 720p frame fixtures—zero live API keys or live LoL client required.
6. **Honest verification reporting:** Clearly separate what was verified in automated tests/CI vs. what remains unverified on a real macOS/Windows machine with the live League client.

## Roster
- [orchestrator.md](./orchestrator.md) — Milestone pacing, issue triage, parallel PR coordination.
- [architect.md](./architect.md) — Schema contracts, Riot-safety boundaries, module design.
- [dev.md](./dev.md) — Implementation, unit tests, Draft PR creation, addressing review/QA feedback.
- [qa.md](./qa.md) — Adversarial tests, fallback/i18n/word-count guards, `qa:approved|changes`.
- [reviewer.md](./reviewer.md) — Code quality, Riot-safety audit, conciseness, `reviewer:approved|changes`.
- [merger.md](./merger.md) — Authorized gatekeeper that squash-merges PRs only when Reviewer, QA, and CI are all green.
