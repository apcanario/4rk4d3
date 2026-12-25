rlx: the engines of the toolkit, taken again (RLX-6): DONE, merge only after toolkit 96
Ran in: C-cloud
Did: `engines/lock.json` names the toolkit at fd3a7d7. The four engines and the licence are the same to the byte; no shipped file changed (row 32).
Evidence: docs/CHANGELOG.md, 2026-12-25, RLX-6; `sh tests/all.sh` 0 failures; `npm run front` equal; `npm run front -- plant` 34 planted faults found, 0 not found.
Not verified: a phone, Safari, the Android build, the live site; the frames in a second on a real screen.
Rulings: no new cache name, for no shipped file changed.
For Pedro: (1) the hub draws 15 frames in a second on a screen of 60.2 Hz and is meant to draw 20 (known fault 2 of `tests/front/README.md`): smoother is a change that you see, so it waits for your word. (2) From before: one minute on the phone (open Bricks, keep a finger down, go back with the back gesture, tap a card: it must open; double tap a card fast, go back, tap a card: it must open too), the emulator check (Actions, android, Run workflow), the signing secrets, the phone checks.
NEXT: merge the pull request of RLX-6 after toolkit 96. Then the phone checks of Pedro, rows 10 to 16 and 19. For an agent: nothing is ready.
Where: Pedro's phone | Model: none | Other place: none named in this repo
Paste:
  python3 .agent/board.py next
Notes:
