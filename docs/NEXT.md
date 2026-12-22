P12 (the shared pipeline): DONE
Ran in: C-cloud
Did: project template, guard, gate, one file per backlog row, release path, the shared token check; one repair in `index.html` (sw.js rlx-v36). One pull request from restructure/P12.
Evidence: docs/CHANGELOG.md, 2026-12-22, "Restructure step P12".
Not verified: a phone; the Android build; the live Pages site; `release.yml`; the check `guard` (it reports after the ruleset script).
Rulings: in docs/CHANGELOG.md.
For Pedro: merge the pull request. It publishes the site and starts the Android workflow. Then `python3 .agent/board.py next`: the ruleset script, the signing secrets, the phone checks.
NEXT: row 21, the console line that the release check needs.
Where: C-cloud | Model: Sonnet | Other place: none named in this repo
Paste:
  Read AGENTS.md. Work backlog row 21-release-page-ready-line on a branch and open a pull request.
Notes:
