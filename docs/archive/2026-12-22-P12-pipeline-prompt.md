# Restructure step P12: the prompt of the worker session (2026-12-22)

Adopt the shared pipeline of `apcanario/toolkit` (newest main, v0.26.0 or later) in this repo, on branch `restructure/P12`, one pull request, not merged.
Run `template/adopt.py` and work its hand list: real board states with no line lost; a gate that runs the real check, under 10 minutes, and nothing for a docs-only change; pinned actions in changed workflows; the router text; a nightly run or one reason.
Special for this repo: teach `tests/check.py` which files ship, with no weaker check; a game page without its link to `tokens.css` fails a check; keep the check of `tokens.values.js` and use the toolkit's `tools/tokens.mjs` for `tokens.css`; set `[release].versions` and `code_base`; write the secret renaming for Pedro; `release.py open --dry-run` only; repair the first-frame fault of `hub/life.js` only if it is one line with a test.
What ships does not change otherwise. No question is asked: each open point that can be undone gets a ruling. What does not fit is reported as a gap of the toolkit.
