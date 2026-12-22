# Lean report: 4rk4d3

Measured 2026-12-22. Stack: TypeScript/JavaScript, Python. This report changes no code; the test gate proves each deletion.

Tools: knip 6.53.0, jscpd 5.4.3, size-limit 14.3.0, ruff 0.17.6 (F401, F811, F841), vulture 2.16, deptry 0.25.1 (only those that fit the stack).
Duplication threshold: the jscpd default, a clone of at least 5 lines and 50 tokens (mild mode, no percent limit).

## Findings

priority = (impact + risk) x (6 - effort). Each score is 1 to 5, set by rule for the kind of finding. Risk is the harm of keeping the code.

| what | where | lines | impact | risk | effort | priority |
|---|---|---:|---:|---:|---:|---:|
| duplicate block (copy of tools/social-teaser-post.py:27-64) | tools/social-teaser-story.py:27-64 | 35 | 3 | 4 | 3 | 21 |
| duplicate block (copy of tools/social-teaser-post.py:1-25) | tools/social-teaser-story.py:1-25 | 24 | 3 | 4 | 3 | 21 |
| unused export `publishHits` | shared/pixel.js:420 | 13 | 2 | 2 | 1 | 20 |
| unused function 'apply_mask' (60% sure) | tools/rlx_art.py:248 | 13 | 2 | 3 | 2 | 20 |
| unused export `puttGround` | shared/tokens.js:248 | 10 | 2 | 2 | 1 | 20 |
| unused function 'draw_mono' (60% sure) | tools/rlx_art.py:211 | 8 | 2 | 3 | 2 | 20 |
| unused function 'mask_rounded' (60% sure) | tools/rlx_art.py:235 | 6 | 2 | 3 | 2 | 20 |
| unused export `forceTheme` | shared/tokens.js:170 | 5 | 2 | 2 | 1 | 20 |
| unused export `brickX` | games/bricks/physics.js:154 | 3 | 2 | 2 | 1 | 20 |
| unused export `cloneWorld` | games/pool/sim.js:300 | 3 | 2 | 2 | 1 | 20 |
| unused export `hitTest` | shared/pixel.js:415 | 3 | 2 | 2 | 1 | 20 |
| unused function 'mask_circle' (60% sure) | tools/rlx_art.py:230 | 3 | 2 | 3 | 2 | 20 |
| unused function 'mask_squircle' (60% sure) | tools/rlx_art.py:243 | 3 | 2 | 3 | 2 | 20 |
| unused export `cueBall` | games/pool/sim.js:83 | 1 | 2 | 2 | 1 | 20 |
| unused export `trapOn` | shared/tokens.js:240 | 1 | 2 | 2 | 1 | 20 |
| duplicate block (copy of tests/check.py:923-930) | tests/check.py:939-946 | 8 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:412-418) | tests/check.py:1032-1038 | 7 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:412-418) | tests/check.py:1172-1178 | 7 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:1494-1500) | tests/check.py:1701-1707 | 7 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:718-724) | tests/check.py:2018-2024 | 7 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:1941-1947) | tests/check.py:2083-2089 | 7 | 2 | 4 | 3 | 18 |
| duplicate block (copy of games/pool/pool.js:83-89) | tests/pool-sim.mjs:29-35 | 7 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:999-1004) | tests/check.py:1015-1020 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:1035-1040) | tests/check.py:1175-1180 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/check.py:1579-1584) | tests/check.py:1594-1599 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of games/pool/pool.js:96-101) | hub/cards.js:241-245 | 5 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tools/social-teaser-post.py:66-71) | tools/social-teaser-story.py:66-71 | 5 | 2 | 4 | 3 | 18 |
| unused variable 'MIN_CR_SMALL' (60% sure) | tests/check.py:1026 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `H` is assigned to but never used | tests/check.py:1368 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `r` is assigned to but never used | tests/check.py:1368 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `lay` is assigned to but never used | tests/check.py:344 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'HH' (60% sure) | tests/check.py:496 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'sc' (60% sure) | tests/check.py:496 | 1 | 1 | 2 | 1 | 15 |
| unused attribute 'daemon_threads' (60% sure) | tests/check.py:74 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'GLINT' (60% sure) | tools/rlx_art.py:10 | 1 | 1 | 2 | 1 | 15 |
| unused export `deepestRow` (drop `export` only) | games/bricks/physics.js:144 | 0 | 1 | 2 | 1 | 15 |
| unused export `rowY` (drop `export` only) | games/bricks/physics.js:158 | 0 | 1 | 2 | 1 | 15 |
| unused export `STEP_HZ` (drop `export` only) | games/bricks/physics.js:17 | 0 | 1 | 2 | 1 | 15 |
| unused export `GAP` (drop `export` only) | games/bricks/physics.js:24 | 0 | 1 | 2 | 1 | 15 |
| unused export `ceilingOf` (drop `export` only) | games/bricks/physics.js:256 | 0 | 1 | 2 | 1 | 15 |
| unused export `START_ROWS` (drop `export` only) | games/bricks/physics.js:27 | 0 | 1 | 2 | 1 | 15 |
| unused export `COLOURS` (drop `export` only) | games/bricks/physics.js:29 | 0 | 1 | 2 | 1 | 15 |
| unused export `FULL` (drop `export` only) | games/bricks/physics.js:30 | 0 | 1 | 2 | 1 | 15 |
| unused export `SLIDE_S` (drop `export` only) | games/bricks/physics.js:31 | 0 | 1 | 2 | 1 | 15 |
| unused export `PADDLE_LIFT` (drop `export` only) | games/bricks/physics.js:38 | 0 | 1 | 2 | 1 | 15 |
| unused export `RESPAWN_S` (drop `export` only) | games/bricks/physics.js:39 | 0 | 1 | 2 | 1 | 15 |
| unused export `MAX_BOUNCE` (drop `export` only) | games/bricks/physics.js:40 | 0 | 1 | 2 | 1 | 15 |
| unused export `MIN_ANGLE` (drop `export` only) | games/bricks/physics.js:41 | 0 | 1 | 2 | 1 | 15 |
| unused export `DEFAULTS` (drop `export` only) | games/bricks/physics.js:48 | 0 | 1 | 2 | 1 | 15 |
| unused export `rackPositions` (drop `export` only) | games/pool/sim.js:46 | 0 | 1 | 2 | 1 | 15 |
| unused export `STEP_HZ` (drop `export` only) | games/pool/sim.js:7 | 0 | 1 | 2 | 1 | 15 |
| unused export `newRack` (drop `export` only) | games/pool/sim.js:73 | 0 | 1 | 2 | 1 | 15 |
| unused export `speedOf` (drop `export` only) | games/pool/sim.js:82 | 0 | 1 | 2 | 1 | 15 |
| unused export `placeCue` (drop `export` only) | games/pool/sim.js:98 | 0 | 1 | 2 | 1 | 15 |
| unused export `canVibrate` (drop `export` only) | shared/haptics.js:14 | 0 | 1 | 2 | 1 | 15 |
| unused export `send` (drop `export` only) | shared/haptics.js:20 | 0 | 1 | 2 | 1 | 15 |
| unused export `MIN_GAP_MS` (drop `export` only) | shared/haptics.js:9 | 0 | 1 | 2 | 1 | 15 |
| unused export `SUN_RADIUS` (drop `export` only) | shared/pixel.js:10 | 0 | 1 | 2 | 1 | 15 |
| unused export `MIN_HEIGHT` (drop `export` only) | shared/pixel.js:11 | 0 | 1 | 2 | 1 | 15 |
| unused export `INPUT` (drop `export` only) | shared/pixel.js:14 | 0 | 1 | 2 | 1 | 15 |
| unused export `steppedRect` (drop `export` only) | shared/pixel.js:176 | 0 | 1 | 2 | 1 | 15 |
| unused export `ditherRow` (drop `export` only) | shared/pixel.js:218 | 0 | 1 | 2 | 1 | 15 |
| unused export `GLINTS` (drop `export` only) | shared/pixel.js:275 | 0 | 1 | 2 | 1 | 15 |
| unused export `starsAt` (drop `export` only) | shared/pixel.js:298 | 0 | 1 | 2 | 1 | 15 |
| unused export `isNight` (drop `export` only) | shared/pixel.js:304 | 0 | 1 | 2 | 1 | 15 |
| unused export `sunRuns` (drop `export` only) | shared/pixel.js:315 | 0 | 1 | 2 | 1 | 15 |
| unused export `seaSplit` (drop `export` only) | shared/pixel.js:397 | 0 | 1 | 2 | 1 | 15 |
| unused export `defaultClouds` (drop `export` only) | shared/pixel.js:403 | 0 | 1 | 2 | 1 | 15 |
| unused export `clearStored` (drop `export` only) | shared/pixel.js:441 | 0 | 1 | 2 | 1 | 15 |
| unused export `freshClock` (drop `export` only) | shared/session.js:29 | 0 | 1 | 2 | 1 | 15 |
| unused export `noteHidden` (drop `export` only) | shared/session.js:34 | 0 | 1 | 2 | 1 | 15 |
| unused export `noteShown` (drop `export` only) | shared/session.js:43 | 0 | 1 | 2 | 1 | 15 |
| unused export `SHADE_AMOUNT` (drop `export` only) | shared/tokens.js:103 | 0 | 1 | 2 | 1 | 15 |
| unused export `HIGHLIGHT_AMOUNT` (drop `export` only) | shared/tokens.js:104 | 0 | 1 | 2 | 1 | 15 |
| unused export `HIGHLIGHT_AMOUNT_DARK` (drop `export` only) | shared/tokens.js:105 | 0 | 1 | 2 | 1 | 15 |
| unused export `EDGE_AMOUNT` (drop `export` only) | shared/tokens.js:106 | 0 | 1 | 2 | 1 | 15 |
| unused export `LINE_AMOUNT_DARK` (drop `export` only) | shared/tokens.js:107 | 0 | 1 | 2 | 1 | 15 |
| unused export `TRAP_AMOUNT` (drop `export` only) | shared/tokens.js:108 | 0 | 1 | 2 | 1 | 15 |
| unused export `TRAP_AMOUNT_DARK` (drop `export` only) | shared/tokens.js:109 | 0 | 1 | 2 | 1 | 15 |
| unused export `SAND_TRAP_AMOUNT` (drop `export` only) | shared/tokens.js:110 | 0 | 1 | 2 | 1 | 15 |
| unused export `SAND_TRAP_AMOUNT_DARK` (drop `export` only) | shared/tokens.js:111 | 0 | 1 | 2 | 1 | 15 |
| unused export `POOL_LIFT_DARK` (drop `export` only) | shared/tokens.js:112 | 0 | 1 | 2 | 1 | 15 |
| unused export `REEF_AMOUNT` (drop `export` only) | shared/tokens.js:113 | 0 | 1 | 2 | 1 | 15 |
| unused export `REEF_AMOUNT_DARK` (drop `export` only) | shared/tokens.js:114 | 0 | 1 | 2 | 1 | 15 |
| unused export `DECOR_AMOUNT` (drop `export` only) | shared/tokens.js:115 | 0 | 1 | 2 | 1 | 15 |
| unused export `DECOR_AMOUNT_DARK` (drop `export` only) | shared/tokens.js:116 | 0 | 1 | 2 | 1 | 15 |
| unused export `INLET_LIFT` (drop `export` only) | shared/tokens.js:117 | 0 | 1 | 2 | 1 | 15 |
| unused export `INLET_LIFT_DARK` (drop `export` only) | shared/tokens.js:118 | 0 | 1 | 2 | 1 | 15 |
| unused export `INK_CLOUD_AMOUNT` (drop `export` only) | shared/tokens.js:119 | 0 | 1 | 2 | 1 | 15 |
| unused export `LIGHT` (drop `export` only) | shared/tokens.js:121 | 0 | 1 | 2 | 1 | 15 |
| unused export `DARK` (drop `export` only) | shared/tokens.js:127 | 0 | 1 | 2 | 1 | 15 |
| unused export `DUSK` (drop `export` only) | shared/tokens.js:205 | 0 | 1 | 2 | 1 | 15 |

## Totals

- Lines of code (non-blank, TypeScript/JavaScript, Python): 6947
- Lines flagged: 211
- Duplicate blocks: 14
- Unused dependencies: 0
- Full test run: not available (no .gate/ledger.json)

## Likely false positives

Not counted above. Check each one before any deletion.

- unused file at `hub/cards.js`: `README.md` names `cards.js`.
- unused file at `hub/life.js`: `README.md` names `life.js`.
- unused file at `tests/bricks-sim.mjs`: `.agent/profile.toml` names `bricks-sim.mjs`.
- unused file at `tests/contrast.mjs`: `.agent/profile.toml` names `contrast.mjs`.
- unused file at `tests/haptics-native.mjs`: `.agent/profile.toml` names `haptics-native.mjs`.
- unused file at `tests/pool-sim.mjs`: `.agent/profile.toml` names `pool-sim.mjs`.
- unused method 'log_message' (60% sure) at `tests/check.py:59`: its class has a base class, so the method may override one the base calls.

Files loaded by HTML, a worker or a worklet. knip got them as entry points for this run. To make that permanent, add an `entry` (not an ignore) to the knip config:

```json
{"entry": ["games/bricks/bricks.js", "games/pool/pool.js"]}
```

- `games/bricks/bricks.js`, loaded by `games/bricks/index.html`
- `games/pool/pool.js`, loaded by `games/pool/index.html`

## Proposed budgets

Today's value plus 5 %, for `.agent/profile.toml`. A budget stops growth; cutting comes later.

```toml
[budget]
code_lines = 7295
# full_minutes: not proposed, no full-run time
```

## Notes

- Not counted: `docs/`, build output, vendored and minified files; lines in HTML, CSS and other languages.
- knip: `.` has no node_modules; install first for exact dependency findings.
- size-limit: not applicable, the repository builds no bundle (no bundler and no size-limit config).
- deptry: not applicable, no pyproject.toml or requirements.txt at the root.

## Checked by hand (2026-12-22)

The 15 findings of priority 20 or more, each searched by name in the code, the tests and the script in `index.html`.

| finding | result | evidence or reason | row |
|---|---|---|---|
| duplicate, `social-teaser-story.py:1-25` | true | same header as the post script; one size differs | L1 |
| duplicate, `social-teaser-story.py:27-64` | true | same drawing code; some positions differ | L2 |
| `apply_mask` (`tools/rlx_art.py`) | true | no caller. It may be the only recipe for the masked launcher icons | L3 |
| `draw_mono` | true | no caller. Same note (monochrome icon) | L4 |
| `mask_rounded` | true | no caller | L5 |
| `mask_circle` | true | no caller | L6 |
| `mask_squircle` | true | no caller | L7 |
| `cueBall` (`games/pool/sim.js`) | true | the definition is the only mention | L8 |
| `trapOn` (`shared/tokens.js`) | true | the definition is the only mention; left from Putt | L9 |
| `publishHits` | false | the script in `index.html` calls it | |
| `hitTest` | false | the script in `index.html` calls it | |
| `puttGround` | false | `tests/check.py` calls it (a Putt name that the test still reads) | |
| `forceTheme` | false | `tests/bricks-sim.mjs` calls it | |
| `brickX` | false | `tests/bricks-sim.mjs` calls it | |
| `cloneWorld` | false | `tests/check.py` calls it | |

Findings under priority 20 are not checked.

## Rows worked (2026-12-22, step H3)

The tables above are the measurement before these rows.

| row | result | lines before and after |
|---|---|---|
| L1, L2 | true; shared code is `tools/rlx_teaser.py` | 206 to 114 |
| L3 to L7 | true; five functions removed from `tools/rlx_art.py` | 260 to 215 |
| L8 | true; `cueBall` removed | 302 to 301 |
| L9 | true; `trapOn` removed | 272 to 270 |

No false positive. New and unread since L9: `TRAP_AMOUNT`, `TRAP_AMOUNT_DARK`, `trapAmount` in `shared/tokens.js` (no row).
