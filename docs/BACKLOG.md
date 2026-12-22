# RLX: backlog

Rows are defined in docs/V2.md. Nothing is built that is not a row here. A done row leaves the Queue.

## Queue

## Done

- PF3 (2026-12-11): `portfolio/` rewritten to the portfolio's new shape and tone (its row T3c): four calls, three changes of course, Pedro's own line on use. Docs and `portfolio/` only; no shipped file changed.

- PF2 (2026-11-30): the opening passage in `portfolio/case.toml` (`why` from the portfolio's `docs/NARRATIVE.md`, `summary` cut to the result). Docs and two `portfolio/` files (`case.toml`, `notes.md`) only; no shipped file changed.

- PF1 (2026-11-27): `portfolio/`, the case study folder for `apcanario/portfolio` (story, ten decisions in review, IA and decision diagrams, v2 screens). Docs and one test line only; no shipped file changed.

- V2 (2026-11-27): v1 archived at branch `archive/v1`; main is Bricks and Pool only (docs/V2.md). Headless only; nothing confirmed on a phone.

## Proposed

- Phone: pull length for full power (`pullCapPx` 20 in `games/pool/pool.js`): does 20 logical px (about 53 CSS px) feel like little thumb travel?
- Phone: break strength (`launchSpeed` 300): does a full pull break the rack hard enough, not too hard?
- Phone: how long balls roll (`decel` 38): too long a wait before the next shot, or too short?
- Phone: pocket size (corner radius 9, side radius 8): too generous, too tight?
- Phone: haptics told apart (release 10 ms, ball 6, cushion 4, pot 24, new rack 30; the shared 40 ms gate may drop a quiet one after a loud one).
- Phone: the two-card hub (Bricks left, Pool right, low in the thumb's reach): taps land, the Pool card reads as a table.
- Phone: dark on the device (Pool's table and pocket rings, the hub, at night).
- Tag `v1` is missing: the session's proxy refused tag pushes and the GitHub API write. Branch `archive/v1` holds the same commit (`b8209ba`). From a computer: `git fetch origin archive/v1 && git tag -a v1 -m "RLX v1: hub and five games (Bricks, Catch, Putt, Stack, Glide)" b8209ba && git push origin v1`.
- Play listing: `docs/play/` screenshots and listing text name five games and are stale. Not redone (the Play account is on hold).
- Phone: the living hub (`hub/life.js`, `LIFE`): pace, too busy or too calm, battery.
- L1 (lean report, priority 21): `tools/social-teaser-story.py` lines 1-25 copy the header of `social-teaser-post.py`; share it.
- L2 (lean report, priority 21): `tools/social-teaser-story.py` lines 27-64 copy the drawing code of `social-teaser-post.py`; share it.
- L3 (lean report, priority 20): `apply_mask` in `tools/rlx_art.py` has no caller. Before a delete: it may be the only recipe for the masked launcher icons.
- L4 (lean report, priority 20): `draw_mono` in `tools/rlx_art.py` has no caller. Same note as L3 (monochrome icon).
- L5 (lean report, priority 20): `mask_rounded` in `tools/rlx_art.py` has no caller. Same note as L3.
- L6 (lean report, priority 20): `mask_circle` in `tools/rlx_art.py` has no caller. Same note as L3.
- L7 (lean report, priority 20): `mask_squircle` in `tools/rlx_art.py` has no caller. Same note as L3.
- L8 (lean report, priority 20): delete `cueBall` in `games/pool/sim.js`; nothing reads it (a shipped file: bump `sw.js`).
- L9 (lean report, priority 20): delete `trapOn` in `shared/tokens.js`; nothing reads it (a shipped file: bump `sw.js`).
- L10 (duplicates of the toolkit): `tools/make-icons.py` with `tools/rlx_art.py`, `tools/social-teaser-*.py` with `tools/rlx_font.py`, and `tests/contrast.mjs` stay. The media kit cannot draw from code, and `tokens/contrast.py` has no delta E or edge rule. The kit also has no init script to seed `Math.random`, so Pool's screenshot differs between runs. Remove each when the kit can do its work.
