# Prompt: restructure lane for 4rk4d3, steps D2 and G2 (2026-12-22)

The session prompt, shortened to the work it set. Who sent it: the conductor session of the restructure run.

- D2, the standard set, as in `apcanario/rdr`: `.agent/profile.toml`, `AGENTS.md` (rdr's router text byte for byte, the process line, pointers to this repo's rules), `CLAUDE.md` as one line, `docs/NEXT.md`, a SessionStart hook that prints it, `.agent/skills.lock` and its check. No app file changes. No CI job. `.github/` not touched.
- Stop check: if a rule here forbids a process from outside, do only G2 and change no rule.
- G2: run `apcanario/toolkit` (pin b5efe142c746a02516074a0936d8315969d53794) `tokens/extract.py` on `shared/theme.css`; commit `design/tokens.json` and `design/tokens-report.md`; list every value where `theme.css` and `tokens.js` disagree. No CSS, JS or template change.
- One pull request from `restructure/lane`, not merged by the worker.
