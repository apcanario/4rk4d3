The new icon and the store pictures (ICON, STORE) are ready in a pull request; it waits for Pedro's first upload to Google Play
Ran in: C-cloud
Did: one drawing (`design/icon.svg`) and one script for all 17 icon files; `npm run play:shots` makes the whole store kit: icon, feature graphic, five phone screenshots with captions. Row 37 closed.
Evidence: docs/CHANGELOG.md, 2026-12-26; `sh tests/all.sh` 0 failures; `npm run front` equal to the record; `docs/plans/icon/icon-before-after.png`.
Not verified: the Android build with the new icon, a launcher, a phone, the screens of the Play Console.
Rulings: the captions are English for both languages; no pictures for tablets (there were none; row 36 is open).
For Pedro: (1) `docs/play/README.md`, from step 1. The texts and pictures are the ones of the branch `sprint/ICON` (`docs/play/listing.md`). The file to upload in step 4 comes from `main`, so the app has the old icon and the old name `rlx` on the phone until the next upload. The store title that he types is `ks rlx`. (2) His own words for the privacy page in the app (`res/values/privacy.xml`, `values-pt/`) and for `next` in `portfolio/case.toml`: both are placeholders. (3) A stat in `portfolio/case.toml` says "0 numbers, buttons, words or settings on any screen": the privacy page has words now, so it is true of the games only.
NEXT: Pedro's first upload; after it, merge the pull request of ICON and STORE and look that the run of `android.yml` on `main` is green.
Where: Pedro's laptop | Model: none | Other place: none named in this repo
Paste:
  python3 .agent/board.py next
Notes:
