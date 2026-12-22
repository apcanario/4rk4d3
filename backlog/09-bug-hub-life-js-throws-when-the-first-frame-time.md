---
id: 09-bug-hub-life-js-throws-when-the-first-frame-time
type: code
size: S
state: done
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: tests/check.py: the hub draws with no error when its first frame is earlier than its start
claim:
---

# Bug: hub/life.js throws when the first frame time is earlier

Bug: `hub/life.js` throws when the first frame time is earlier than the hub's start (`tm` below 0 gives a negative gull sprite index). Found 2026-12-22 (G4); on main before it.

Section: Proposed

Repaired 2026-12-22 (P12): one line in `index.html` keeps the hub's clock at 0 or above. Test: `tests/check.py`, part `hub-first-frame`.
