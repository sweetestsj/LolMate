## Summary
<!-- Concise description of changes and linked issue (e.g., Closes #1) -->

## Riot-Policy Safety Check
- [ ] Zero live PvP tactical alerts, overlays, or timers
- [ ] Zero memory reading or process injection
- [ ] Strictly post-game / replay coaching (plus bounded local ring-buffer cleanup if touching capture)

## Verification
- [ ] Backend checks (`ruff check .`, `pytest`)
- [ ] Frontend checks (`npx tsc --noEmit`, `npm test`, `npm run build`)
- [ ] `EN` and `한국어` parity verified (if user-facing strings or prompts changed)

### Unverified on real machine / live LoL client
<!-- Explicitly note anything not yet tested on a real macOS/Windows LoL client -->
- N/A (or list specific items)

## Approval Gates
- `reviewer:approved`
- `qa:approved`
- CI green
- Human approval required before merge
