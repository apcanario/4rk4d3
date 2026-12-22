# RLX: backlog

Rows are defined in docs/V2.md. Nothing is built that is not a row here. A done row leaves the Queue.

## Queue

## Done

- Restructure G4 (2026-12-22): the colour values are built from `design/tokens.json` into `shared/tokens.css` and `shared/tokens.values.js`; no value changed. sw.js rlx-v35. Headless only.

- L8, L9 (2026-12-22): `cueBall` removed from `games/pool/sim.js` (302 lines to 301) and `trapOn` from `shared/tokens.js` (272 to 270); nothing read them. sw.js rlx-v34. Headless only.

- L3 to L7 (2026-12-22): `apply_mask`, `draw_mono`, `mask_rounded`, `mask_circle`, `mask_squircle` removed from `tools/rlx_art.py`; no caller. The icons and teasers it draws are unchanged, pixel for pixel. 260 lines to 215. The old recipe for the masked Android launcher icons is in git at `f20cbe7`. No shipped file changed.

- L1, L2 (2026-12-22): the two teaser scripts draw from `tools/rlx_teaser.py`; both pictures unchanged, pixel for pixel. 206 lines to 114. No shipped file changed.

- PF3 (2026-12-11): `portfolio/` rewritten to the portfolio's new shape and tone (its row T3c): four calls, three changes of course, Pedro's own line on use. Docs and `portfolio/` only; no shipped file changed.

- PF2 (2026-11-30): the opening passage in `portfolio/case.toml` (`why` from the portfolio's `docs/NARRATIVE.md`, `summary` cut to the result). Docs and two `portfolio/` files (`case.toml`, `notes.md`) only; no shipped file changed.

- PF1 (2026-11-27): `portfolio/`, the case study folder for `apcanario/portfolio` (story, ten decisions in review, IA and decision diagrams, v2 screens). Docs and one test line only; no shipped file changed.

- V2 (2026-11-27): v1 archived at branch `archive/v1`; main is Bricks and Pool only (docs/V2.md). Headless only; nothing confirmed on a phone.

## Proposed

- Bug: `hub/life.js` throws when the first frame time is earlier than the hub's start (`tm` below 0 gives a negative gull sprite index). Found 2026-12-22 (G4); on main before it.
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
- L10 (duplicates of the toolkit): `tools/make-icons.py` with `tools/rlx_art.py`, `tools/social-teaser-*.py` with `tools/rlx_font.py`, and `tests/contrast.mjs` stay. The media kit cannot draw from code, and `tokens/contrast.py` has no delta E or edge rule. The kit also has no init script to seed `Math.random`, so Pool's screenshot differs between runs. Remove each when the kit can do its work.
