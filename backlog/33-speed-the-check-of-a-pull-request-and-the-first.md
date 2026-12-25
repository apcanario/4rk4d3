---
id: 33-speed-the-check-of-a-pull-request-and-the-first
type: code
size: S
state: done
blocked_by: []
touches: tests/check.py, games/bricks/index.html, games/pool/index.html, sw.js
needs_pedro:
place:
model:
done_when: sh tests/all.sh passes, and the changelog has the numbers before and after
claim:
closed: 2026-12-25
---

# Speed: the check of a pull request, and the first load of a game

The parts of tests/check.py run side by side, and each game page names its modules. What was measured and left as it is stands in docs/CHANGELOG.md, 2026-12-25, row RLX-5.
