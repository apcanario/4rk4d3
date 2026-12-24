---
id: 30-the-tap-after-a-quick-stroke-measured-none-is-lo
type: code
size: S
state: done
blocked_by: []
touches: tests/check.py, hub/main.js
needs_pedro:
place:
model:
done_when: python3 tests/check.py --only strokes passes
claim:
closed: 2026-12-24
---

# The tap after a quick stroke: measured, none is lost

Chromium takes a quick stroke for a throw and drops the click of the next tap. rlx hears pointers, not clicks, so a person loses nothing. Kept as a test (part strokes of tests/check.py). Entry in docs/CHANGELOG.md, 2026-12-24, row RLX-4.
