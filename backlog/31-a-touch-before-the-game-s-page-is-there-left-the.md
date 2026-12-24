---
id: 31-a-touch-before-the-game-s-page-is-there-left-the
type: code
size: S
state: done
blocked_by: []
touches: hub/main.js, tests/check.py
needs_pedro:
place:
model:
done_when: python3 tests/check.py --only early passes
claim:
closed: 2026-12-24
---

# A touch before the game's page is there left the hub deaf

A second touch while the game's page was still on its way (a double tap on a card, a slow phone), then back: no card opened until a new load. And a finger that came so early did nothing until it lifted. Entry in docs/CHANGELOG.md, 2026-12-24, row RLX-4.
