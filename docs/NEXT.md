rlx on the newer engines, the emulator walk, the faults of a fresh player (RLX-3): DONE
Ran in: C-cloud
Did: engines `stage` and `haptics` of the toolkit at ea899ad, `shared/frames.js` gone; `tools/android-smoke.sh` and its judge repaired, with `tests/android-smoke.mjs`; the ready line (row 21); the hub rests behind a game (row 27); six faults that a fresh player found (row 28).
Evidence: docs/CHANGELOG.md, 2026-12-24; `sh tests/all.sh`; `npm run front -- plant`: 33 of 33.
Not verified: a phone, an emulator, the Android build; the live site.
Rulings: the first finger on a card wins; a pull before a new rack is ignored. No play value of Pool changed.
For Pedro: (1) one minute on the phone: open Bricks, keep a finger down, go back with the back gesture, tap a card: it must open. (2) The emulator check, when wanted: Actions, android, Run workflow. (3) From before: the signing secrets, the phone checks (`python3 .agent/board.py next`).
NEXT: row 29, one line in the toolkit's `pixelStage`, then take the engine again here. No other row is ready for an agent.
Where: C-cloud, in apcanario/toolkit | Model: a small one is enough | Other place: none named in this repo
Paste:
  In apcanario/toolkit, engines/stage/stage.js, pixelStage: draw the strips above and under the picture from x over w * k, then fill the corners, with a test. Why: apcanario/4rk4d3, backlog row 29.
Notes:
