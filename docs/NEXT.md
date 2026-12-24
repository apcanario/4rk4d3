rlx on three engines of the toolkit (RLX-1): DONE
Ran in: C-cloud
Did: random, haptics and stage from the toolkit, none changed; the hub's script in `hub/main.js`; the loose type check; `npm run front`, the app on a held clock against the record of `main`.
Evidence: docs/CHANGELOG.md, 2026-12-24; `sh tests/all.sh`; `npm run front`.
Not verified: a phone; the Android build; the live Pages site; a WebView older than version 85.
Rulings: four, in the changelog.
For Pedro: (1) merge the pull request: it publishes the site and builds the APK. (2) Two minutes on the phone: both games, lift, back, another app and back. It must feel as before. (3) A yes for two small diffs, in `.agent/gate.toml` and `android.yml` (in the pull request). (4) From before: the signing secrets, the phone checks (`python3 .agent/board.py next`).
NEXT: row 21, the console line that the release check needs (now in `hub/main.js`).
Where: C-cloud | Model: Sonnet | Other place: none named in this repo
Paste:
  Read AGENTS.md. Work backlog row 21-release-page-ready-line on a branch and open a pull request.
Notes:
