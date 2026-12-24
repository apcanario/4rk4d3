---
id: 25-rlx-2-gate-paths-and-case-folder
type: code
size: S
state: done
blocked_by: []
touches: .agent/gate.toml, .github/workflows/android.yml, portfolio/
needs_pedro:
place: C-cloud
model:
done_when: a change in engines/ alone starts the checks and the Android build, and portfolio/ is the approved folder with 0 errors
claim:
---

# The gate paths for engines/, and the approved case folder (restructure row RLX-2)

Done 2026-12-24. The entry is in `docs/CHANGELOG.md`.
