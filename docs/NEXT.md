rlx: a faster check, and a faster first load of a game (RLX-5): DONE
Ran in: C-cloud
Did: the parts of `tests/check.py` run side by side; the game pages name their modules; two holes in the runner closed (row 33). Rows 26, 27, 29 and 31 were closed before.
Evidence: docs/CHANGELOG.md, 2026-12-25, RLX-5, with the numbers before and after; `sh tests/all.sh`: 98 s, before 221 s; `npm run front` equal.
Not verified: a phone, an emulator, the Android build; the live site; the frames in a second on a real screen.
Rulings: one part of the check for each processor. No look, word, sound, play value or stored thing changed.
For Pedro: (1) the hub draws 15 frames in a second on a screen of 60.2 Hz and is meant to draw 20 (known fault 2 of `tests/front/README.md`): smoother is a change that you see, so it waits for your word. (2) From before: one minute on the phone (open Bricks, keep a finger down, go back with the back gesture, tap a card: it must open; double tap a card fast, go back, tap a card: it must open too), the emulator check (Actions, android, Run workflow), the signing secrets, the phone checks.
NEXT: the phone checks of Pedro, rows 10 to 16 and 19. For an agent: row 32, only when the engines of the toolkit have changed.
Where: Pedro's phone | Model: none | Other place: none named in this repo
Paste:
  python3 .agent/board.py next
Notes:
