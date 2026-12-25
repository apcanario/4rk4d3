rlx on Google Play (RLX-9): all that does not need Pedro is DONE; his steps are open
Ran in: C-cloud
Did: the listing in two languages, five screenshots and the graphic from the real app, the forms with a proof, the privacy page made true, the privacy page in the app by a long press on the icon (Pedro said yes), the Android manifest, `npm run play:shots` and `npm run play:walk`. Rows 10 to 13, 16, 18, 19 and 34 closed.
Evidence: docs/CHANGELOG.md, 2026-12-25, RLX-9; `sh tests/all.sh` 0 failures; `npm run play:walk` ok.
Not verified: the Android build of the privacy page and the manifest (the first run of `android.yml` on `main` says it), the bundle from the inside, an emulator, a phone, the screens of the Play Console.
Rulings: target age 18 and over, as a proposal.
For Pedro: (1) `docs/play/README.md`, from step 1. (2) His own words for the privacy page in the app (`res/values/privacy.xml`, `values-pt/`) and for `next` in `portfolio/case.toml`: both are placeholders. (3) A stat in `portfolio/case.toml` says "0 numbers, buttons, words or settings on any screen": the privacy page has words now, so it is true of the games only.
NEXT: merge the pull request of RLX-9, then look that the run of `android.yml` on `main` is green: it is the first build of the privacy page.
Where: Pedro's laptop | Model: none | Other place: none named in this repo
Paste:
  python3 .agent/board.py next
Notes:
