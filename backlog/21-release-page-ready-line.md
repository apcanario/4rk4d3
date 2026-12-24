---
id: 21-release-page-ready-line
type: code
size: S
state: done
blocked_by: []
touches: hub/main.js, sw.js
needs_pedro:
place: C-cloud
model: sonnet
done_when: sh tests/all.sh passes and hub/main.js logs the line after the first draw
claim:
closed: 2026-12-24
---

# The release check needs the line: release: page ready

The check `release-smoke` of a release pull request fails unless the app says `console.log('release: page ready')` when the hub is first drawn (toolkit `release/README.md`). Put it in `hub/main.js` (the hub's script since RLX-1), bump `sw.js` VERSION. No release pull request passes before this.
