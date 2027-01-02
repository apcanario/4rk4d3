## How work runs here (router, from the vault system/pipeline/router.md)
1. Read `.agent/profile.toml`, then `docs/NEXT.md`. Pedro's `Notes:` line and carried items come first.
2. Before you start, say in one line where the task should run (`system/pipeline/places.md` in the vault). If it can run cheaper with the same quality, say so and give the line to paste there.
3. Class the request: type `code`, `text` or `data` (default: the profile's `type`); size `trivial`, `row`, `bundle` or `product`.
4. Say in one line which stages will run. The list is in the vault's `system/pipeline/manifest.toml`: the type's stages, less the ones its size drops.
5. Open a stage file (`system/pipeline/stages/<stage>.md` in the vault) only when that stage starts. Do not read them all.
6. Ask one question only when the type is unclear. Otherwise decide and write one `Ruling:` line.
7. No "done" without fresh output of the profile's commands. Agents never run `commands.full`.
8. End each session: write `docs/NEXT.md` in the hand-off shape of `stages/record.md`. Every hand-off names the next step, its place and its model.
9. All text for Pedro follows the Minto Pyramid Principle: the main point first, then at most three points that do not overlap, then the proof under each.

The process is defined in `apcanario/personal-assistant-vault`, `system/pipeline/`. This repo holds only what is special to it.

# RLX (repo 4rk4d3)

This repo had no `CLAUDE.md`. Its rules stay where they were written. Read the one the task needs.

- `README.md`, "Hard rules": Android only, one thumb, no text, nothing stored.
- `README.md`, "Run and deploy": what a merge to `main` ships, the `sw.js` version bump and `FILES`.
- `README.md`, "Record": the changelog entry and the `docs/archive/` rule.
- `README.md`, "Portfolio": when `portfolio/` changes in the same commit; fetch and rebase before every push.
- `README.md`, "Checks": the test commands (`sh tests/all.sh` runs all of them).
- `docs/V2.md`: the spec (look, game values, what is not included).
- `backlog/`: nothing is built that is not a row. One file per row.
- `docs/PLAY.md`: build, signing and release; never put a password or a key in this repo.
- `docs/archive/README.md`: nothing in the archive is edited or deleted.

## Branch and board
- Work on a branch and open a pull request: the checks `gate` and `guard` run there. Never commit to `main`; a merge to `main` publishes the site and builds the APK.
- `sh scripts/guard/verify.sh` is what `gate` runs: changelog, guard files, board, secrets, workflows, tests. A docs-only change runs no test.
- Board: `python3 .agent/board.py next --agent`, `add`, `claim <id>`, `done <id>`, `view`. `docs/BACKLOG.md` is made by `view`; never edit it.
- Guard files (`scripts/guard/`, `.agent/gate.py`, `.agent/board.py`, `tools/tokens.mjs`, `gate.yml`, `guard.yml`) change in `apcanario/toolkit`, not here.
