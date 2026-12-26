# RLX

A one-thumb arcade for an Android phone: two small endless games to pick up and put down. Bricks, and Pool (a beach billiards table). It exists to replace doom scrolling.

v1 (five games) is at branch `archive/v1` (commit `b8209ba`). The spec for v2 is `docs/V2.md`; open rows are one file each in `backlog/` (the view is `docs/BACKLOG.md`); each session is logged in `docs/CHANGELOG.md`. The look follows `docs/style-reference.jpg` (Pool: `docs/style-reference-pool.jpg`).

## Hard rules

- Android only, portrait, one thumb. Vanilla HTML, CSS and JS, ES modules, no dependencies, no build step.
- Full screen. No text, number, button or HUD anywhere, the hub included. No points. No sound. Haptics always on. No settings. One page of text, outside the games and in the Android app only: the privacy policy, by a long press on the icon (Google Play asks for it; Pedro, 25 December 2026).
- Nothing is stored. Opening a game always starts it fresh.
- Home is the Android back gesture. A touch that begins within 24 CSS px of a side edge is ignored.
- No fail state. When a game ends it just starts again.
- Light and dark follow the phone, live, no toggle.

## Layout

- `index.html`, `hub/main.js`, `hub/cards.js`, `hub/life.js`: the hub: two framed cards side by side (Bricks, Pool), low on the screen, under the sunset sky, alive (drifting clouds, gulls, a boat, a swell under the cards, a bouncing ball, a crab; still under reduced motion). A tap opens the game full screen in a frame over the hub; the back gesture returns.
- `design/tokens.json`: the colour values, light and dark. After a change run `npm run tokens` (Node alone) and commit the two built files.
- `design/icon.svg`: the one drawing of the icon. `python3 tools/make-icons.py` makes every icon file from it (web, Android, Google Play); never change one by hand.
- `shared/`: `tokens.css` and `tokens.values.js` (built, never edited), `tokens.js` and `theme.css` (colour sets and page style), `pixel.js` (the screen on the engine `stage`, scene, input values), `haptics.js` (the shared `tick()`, on the engine `haptics`), `native.js` (Android plugin bridge), `session.js` (the in-memory session clock; Bricks reads it, Pool does not).
- `engines/`: small modules of `apcanario/toolkit`, a copy with a lock (`engines/lock.json`), never edited here; a newer copy comes with `python3 <toolkit>/ui/take.py --into engines`.
- `games/bricks/`: Bricks (`bricks.js` drawing and thumb, `physics.js` simulation).
- `games/pool/`: Pool (`pool.js` drawing, thumb, haptics, `CONFIG`; `sim.js` simulation, no DOM).
- `manifest.webmanifest`, `sw.js` (cache-first service worker; `FILES` lists every shipped file), `icons/`.
- `android-app/`: the Capacitor shell with these files bundled (`tools/build-www.mjs` copies `sw.js` FILES). Build and release: `docs/PLAY.md`; CI: `.github/workflows/android.yml`.
- `docs/play/`, `fastlane/metadata/`, `privacy-policy.html`: Google Play: `docs/play/README.md` is the way to the store, step by step; the texts of the listing are in `fastlane/`. `docs/social/`: teasers (still v1).
- `tools/`, `tests/`: helper scripts and tests, not shipped.
- `.agent/`, `scripts/`, `backlog/`, `marketing/`, `requirements.txt`: the shared pipeline and releases (`apcanario/toolkit`), not shipped. GitHub Pages serves them as files; the service worker does not cache them.
- `media.toml`, `media.lock`, `package.json`: the shared media kit (`apcanario/toolkit` `media/`), not shipped. The Play pictures, all of them, come from `npm run play:shots` (`tools/make-icons.py`, then `tools/play-shots.mjs`, on the held clock of `tests/front`, the same each time), not from the kit's `media:shots`. With a clone at `$TOOLKIT`: `media:check` checks the pictures against the lock, `media:lock` writes it again.

All paths are relative, so the site works at a domain root or under `/4rk4d3/`.

## Run and deploy

    python3 -m http.server 8000   # open http://localhost:8000/ in Chrome, device mode 360 to 412 px

GitHub Pages serves `main`, repo root; a change reaches `main` by a pull request. Before a deploy that changes a shipped file, run `tools/bump-sw-version.sh`; add any new shipped file to `FILES` in `sw.js`.

## Record

Record everything: every session and every change to this repo gets a docs/CHANGELOG.md entry (what was done, decided, rejected and why, models that ran), and every artifact a chat produces (spec pages, mockups, plans, reviews, prompts) is saved dated under docs/archive/. Nothing lives only in a chat. Design and review chats included; the changelog entry goes in the same commit as the work. Archive files are named `YYYY-MM-DD-<what>.<ext>`; nothing in `docs/archive/` is edited or deleted. Every session prompt written for this repo carries this rule as a RULE line right after its clone line (Pedro, 6 Dec 2026, standing for every project in the Learning Project).

## Portfolio

`portfolio/` is this project's case study, fetched daily by `apcanario/portfolio` (its `docs/CONTRACT.md` is the shape). It is not shipped in the app. A row that changes anything stated in `portfolio/` updates it in the same commit; a decision worth telling goes into `portfolio/notes.md`. Fetch and rebase before every push.

## Checks

    sh tests/all.sh                 # all of the below; the check `gate` runs it when a change can break something
    node tools/tokens.mjs design/tokens.json shared/tokens.css    # tokens.css matches design/tokens.json
    node tests/tokens.test.mjs      # tokens.values.js matches it
    node tests/bricks-sim.mjs
    node tests/pool-sim.mjs
    node tests/contrast.mjs
    node tests/haptics-native.mjs
    node tests/types.test.mjs       # the loose type check of the toolkit (npm ci first)
    node tests/android-smoke.mjs    # the emulator walk (tools/android-smoke.sh) on a stand-in phone, no emulator
    python3 tests/check.py          # headless Chromium (Playwright, requirements.txt); its parts run side by side; --only a,b runs named parts
    npm run play:walk               # by hand, before an upload to Play: ten minutes of real play with no network, many sizes, large text
    npm run front                   # the app on a held clock against the record of main (npm ci first); tests/front/README.md

Screenshots go to `tests/out/` (ignored by git).
