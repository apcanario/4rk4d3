rlx: the strips line up with the picture, and two lost taps before a game is there (RLX-4): DONE
Ran in: C-cloud
Did: engine `stage` of the toolkit at 81103dd (row 29); the record of the front again, from this branch; the tap after a quick stroke measured: none is lost, no code changed for it, a test kept (row 30); a touch before the game's page is there left the hub deaf after back, repaired (row 31).
Evidence: docs/CHANGELOG.md, 2026-12-24, RLX-4; `docs/plans/rlx-4/strip-before-after.png`; `sh tests/all.sh`; `npm run front -- plant`: 34 of 34; two rounds of a fresh player.
Not verified: a phone, an emulator, the Android build; the live site.
Rulings: no `preventDefault` for a loss that nobody has; the licence of the toolkit ships with the engines. No play value changed. Bricks stays as it is, also the up to 27.7 s without a brick.
For Pedro: (1) one minute on the phone: open Bricks, keep a finger down, go back with the back gesture, tap a card: it must open. Then double tap a card fast, go back, tap a card: it must open too. (2) The emulator check, when wanted: Actions, android, Run workflow. (3) From before: the signing secrets, the phone checks (`python3 .agent/board.py next`).
NEXT: the phone checks of Pedro, rows 10 to 16 and 19. No row is ready for an agent.
Where: Pedro's phone | Model: none | Other place: none named in this repo
Paste:
  python3 .agent/board.py next
Notes:
