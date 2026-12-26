# RLX: changelog

One entry per session: date, row, the models that actually ran, what was built, review findings and fixes, anything deferred.

## [Unreleased]

- Fixed: an error on the first frame of the home screen on some starts.
- Project template updated to v0.27.0-22-g98390dc.
- Project template updated to v0.27.0-799-g29442dac.

## 2026-12-26: a new icon, and the store pictures again (rows ICON and STORE)

ICON, STORE · 2026-12-26 · 22:44 to 23:06 UTC · 23 min

Models that ran: one cloud session and one fresh reader (not named here: no model name in pushed files). sw.js rlx-v40 to rlx-v41. This work is row 37.

Pedro, 26 December 2026: "I wanted a plain font with the circles. Go back to the first ones you drew. Those are the ones." and "Maximize the space of the circles so that they have the same spacing on the left and right."

- **The icon** is the letters rlx and one green circle on a dark ground, in the place of the beach sunset. `design/icon.svg` is the one source; `tools/make-icons.py` makes the 17 files from it: web, Android and Google Play.
- **Two forms.** Square, the drawing as it is: the web icons, the store icon and the old launcher icon with cut corners. Round, smaller and in the middle: the maskable web icon, the old round launcher icon and the adaptive icon, where the 96 units of the drawing take 88 of the 108 dp. The circle is whole in a round mask. Before and after: `docs/plans/icon/icon-before-after.png`.
- **Tests** (`tests/check.py`): the drawing to the byte; each icon file in its size, 32 bit, the same as the script makes; no icon file that is not named; nothing of the mark outside the circle that a launcher may cut. They replace the two checks that held the sunset ("the approved icon").
- **The store pictures** (Pedro, the same day: "take new screenshots, update the everything that's needed to match the fonts and colors"): `npm run play:shots` makes the whole kit, the icons too. The feature graphic is the mark, large; it is a PNG now, not a JPEG. Five phone screenshots of real play, each in a dark frame with a caption in DM Sans and one green circle. The font is a package for the script (`@fontsource/dm-sans`); the app does not load it.
- **Captions,** each word for word in the English listing: "Calm one-thumb games", "The wall never ends", "Pull back", "Light or dark mode", "Pot any ball".
- **The frame** is the same in all apps of the family, and its screen (920 x 1520) is a little wider than a phone. The app draws in whole pixels, so the pictures are taken in that shape at 1920 pixels high and made smaller. Pool then shows narrow sides, a little of what row 36 names.
- **The name of the installed app** is `ks rlx` (Pedro, the same day: "And it's all lowercase. It's always been lowercase."): the Android label, `appName`, and `name` and `short_name` of the manifest. It is not on a screen of the app, in the icon or in a picture. Package, manifest id, start_url and scope stay. A test holds these places, and the name that `android.yml` looks for in the built app, to one constant. One line of `.github/workflows/android.yml` changes with it (Pedro said yes): with the old name there, the run on `main` would stop before it makes the signed bundle.
- **Tests:** the limits of Google Play for the icon, the graphic and the screenshots, and that `docs/play/listing.md` names each picture. The texts of the listing do not change: what they say about the look is about the games, and it is still true.
- The look of the hub and the games does not change: `npm run front` is equal to the record. The teasers in `docs/social/` keep the sunset, and so does `tools/rlx_art.py`, which draws them.

Not made: pictures for tablets (the kit had none, and Pool on a tablet waits for a word of Pedro, row 36); a Portuguese set with Portuguese captions.

Not verified: the Android build with the new icon, a launcher, a phone, the screens of the Play Console.

## 2026-12-25: rlx ready for Google Play, as far as it goes without Pedro (restructure run, row RLX-9)

Models that ran: one cloud session and one fresh reader (not named here: no model name in pushed files). No shipped web file changed, so sw.js stays rlx-v40.

Pedro, on question cards of 25 December 2026: "Does an app go on Google Play now?": "rlx first". "Does Pool feel right under your thumb?": "All feels right". "Is the moving home screen of rlx right?": "Right, keep it".

- **What was there:** target Android 16 (API 36), which Play asks of a new app since 31 August 2026; version 2.0; an adaptive icon with a monochrome layer; the one permission, vibration; no native library in the Capacitor package or in the code of the app, so the 16 KB rule should ask nothing (the bundle was not looked into). `android.yml` builds a signed bundle on each push to `main` (run 31: success, 2.8 MB), so the upload key exists.
- **Found:** Google wants a privacy policy link or text inside each app, also one that collects nothing. rlx had none, and "no text" is a hard rule. Pedro, asked on the same day, said yes to an entry by a long press on the icon (row 34).
- **The privacy page in the app:** a static Android shortcut opens `PrivacyActivity`, a short text in English and Portuguese, a placeholder of his words. No WebView, no request; it follows dark mode and the text size of the system. The hub and the games do not change. The README rule names this one exception. `tests/check.py` holds the way from the icon to the page and the two languages; it says "two activities" where it said one. `PrivacyActivity.java` compiles here against the classes of Android 16 (Robolectric, Maven Central), and each `android:` attribute used is a public one there; the resources were not built.
- **The Android manifest,** two lines: the app says that it is a game, for since Android 16 only a game may keep to portrait on a screen of 600 dp or more; and the WebView sends no diagnostic data to Google, so that "nothing is sent" is true with no "but". `tests/check.py` holds both.
- **The privacy page** named "a block lands", from a game that is gone. Repaired. New, for Google asks for it: who makes the app, how long data is kept, how to delete it (there is none).
- **The listing** in English and Portuguese of Portugal, in `fastlane/metadata/android/`, where `release.yml` would read it. The old text and pictures named four and five games. `tests/check.py` counts title, short and full text in both languages (before: the short text in one).
- **The pictures:** `npm run play:shots`, from the real app on the held clock of `tests/front`: two runs give the same bytes. Five phone screenshots, and a feature graphic that is the hub on a wide screen. The old graphic showed the games that are gone.
- **The forms:** `docs/play/data-safety.md` with a proof for each claim, `docs/play/content-rating.md`, and `docs/play/README.md`, Pedro's steps in order. `docs/PLAY.md` section 4 points there.
- **`npm run play:walk`,** new, by hand: the files of the app with no network from the first start, six sizes in light and in dark with text at 200 percent, each turned; then ten real minutes of play. 10.0 minutes: 23 games, bricks went in 59 of 72 strokes, balls rolled after 93 of 99 pulls, 345 requests and each one a file of the app, nothing stored, 464 vibrations to the plugin of the app, memory 1.6 to 1.9 MB, no error. It runs in Chromium: it says nothing about the WebView of a phone.
- **A fresh reader** found 12 points, all repaired. The worst: the walk could not see that a game stored an `rlx.` key, for the next page takes such a key away; nor that Pool did not shoot; nor text on the canvas. Each of the three, planted, is red now. The others: steps that `docs/play/README.md` left out, sentences on vibration that said more than the code does, and an aim in a picture that put the white ball in a pocket.
- **Found, not changed:** on a tablet or an open foldable the pockets of Pool run on to the sides as blue bands (row 36). A phone does not have it.
- Closed with the answers: rows 10 to 13, 16 and 19; and 18 with this work. The question about the home screen did not name the dark mode (row 16) or the battery (row 19); both rows say so.

Rejected: to start the Android workflow from this branch (it reads the signing secrets); the shared media kit for the pictures (it cannot hold the chance of Pool, and its repo is not in reach here).

Ruling: target age 18 and over, as a proposal (cost if wrong: one form).

Not verified: the Android build of the privacy page and of the new lines of the manifest (Google's SDK host is refused here; the first run of `android.yml` on `main` says it); the signed bundle from the inside; an emulator; a phone; the screens of the Play Console.

## 2026-12-25: the engines of the toolkit, taken again (restructure run, row RLX-6)

Models that ran: one cloud session and one fresh reader (not named here: no model name in pushed files). sw.js stays rlx-v40. This work is row 32.

- **The lock names the toolkit at fd3a7d7** (before: 81103dd). Of `engines/` only `storage` changed between the two, and rlx stores nothing, so it does not use it. `haptics.js`, `haptics-native.js`, `random.js`, `stage.js` and `LICENSE` are the same to the byte. The one line that changed is `commit` in `engines/lock.json`; `take.py` of the toolkit wrote it.
- The three points of "When an app takes the new version" in the toolkit's changelog are all about `storage`: nothing to do here.
- **No new cache name.** No file of `FILES` in `sw.js` changed, and a new name makes each phone load all files again for nothing. Step 7 of row 32 asked for one; the rule in the README is for a changed shipped file.
- That commit is in a branch of the toolkit, pull request 96, and not in its `main` yet. This change goes to `main` only after it.
- Checks: `take.py --check engines` and `tests/taken.mjs`: each file is the one of the lock. `sh tests/all.sh`: 0 failures. `npm run front`: equal to the record (48 runs, 43,892 frames, 286 pictures, 1,701 vibrations). `npm run front -- plant`: 34 planted faults found, 0 not found.

Ruling: take the commit although no engine changed, for the row is done when the lock names it (cost if wrong: one line in `engines/lock.json`).

Not verified: a phone, Safari, the Android app, the live site. No shipped file changed.

## 2026-12-25: a faster check, and a faster first load of a game (restructure run, row RLX-5)

Models that ran: one cloud session and one fresh reader (not named here: no model name in pushed files). sw.js rlx-v39 to rlx-v40. Rows 26, 27, 29 and 31 were closed before this session, and no other row was ready for an agent. This work is row 33.

- **The check** (`sh tests/all.sh`), same machine with 4 processors: 221 s before, 98 s now. `tests/check.py` was 185 s of it and waited most of that time. Its parts now run side by side, each in a process of its own, one for each processor: 60 s. The same 1,110 checks, and one new; what they say comes in the same order. `--only` runs the named parts one after the other, as before. The part `pool` is two parts now, `pool` and `pool-dark`.
- 6 and 8 parts at the same time also passed (49 s and 43 s; the one red line named the temporary copy of the script). Not taken: some tests judge real time, and a machine of GitHub is less quiet than this one.
- A hole is closed: a wrong name after `--only` ran nothing and was green. A part that stops before its end, checks nothing, or hangs for 10 minutes is a failure with its name. Tried with planted faults of each kind: all red.
- **A fresh reader** compared both versions of the script (the same checks, in the same order) and ran the new one 7 times, also on 2 processors: no red line. Repaired after its report: a part that left early without an error was green, a hang had no limit, and the new test of the modules did not see each way to write an import.
- **The first load of a game.** The game pages did not name their modules, so each file waited for the one before it. Now they do, as the hub does since RLX-1. HTTP/2, gzip, 150 ms for each answer, processor 4 times slower, middle of 4, old and new in turns:

| First visit | Before | Now |
|---|---|---|
| Tap on the card to Bricks there | 1,028 ms | 560 ms |
| Tap on the card to Pool there | 1,022 ms | 539 ms |
| Bricks opened by its own address | 954 ms | 488 ms |
| Pool opened by its own address | 957 ms | 486 ms |

  It is for a first visit in a browser, before the service worker has the files. On later visits a game is there after about 190 ms, before and now. The Android app has its files with it, so expect no such gain there. The cost: about 0.6 KB in all.
- Test: `tests/check.py`, part `static`: each page names each module that it loads, and no other. With one name taken out it is red.
- **Measured, and left as it is:**
  - The hub: 13 requests, 32.7 KB, there after 483 ms on a first visit and 171 ms on the next one, with no request. With all that the service worker keeps: 46 requests, 109 KB.
  - Memory: 1.8 MB at the start, 2.0 MB after ten games, 1.9 MB after twenty; one document, one frame, 31 listeners each time. Nothing is left behind.
  - A frame, processor 6 times slower: hub 1.8 ms, Bricks 1.6, Pool 2.6. Nearly all of it is the one copy of the picture to the screen, in the engine `stage`. To keep the mixed colours would save 1 to 5 percent at most: less than the noise, so it was not built.
- The engines of the toolkit: the four that rlx uses are the same in its `main` today. The steps to take them again are in row 32.
- `npm run front` is equal to the record: no picture, no time and no vibration differs.

Ruling: one part for each processor (cost if wrong: one number in `run_all`, `tests/check.py`).

Not verified: a phone, the Android app, the live site. The frames in a second in real play: here is no graphics card, and the renderer in software gives 30.

## 2026-12-24: the strips line up with the picture, and two lost taps before a game is there (restructure run, row RLX-4)

Models that ran: one cloud session and one fresh player (not named here: no model name in pushed files). sw.js rlx-v38 to rlx-v39.

- **The strips above and under the picture** (row 29, known fault 9 of `tests/front/README.md`): the engine `stage` of `apcanario/toolkit` at 81103dd (before: ea899ad). In Pool a pocket went on there to the side of where it is: at 393 x 873, ratio 3, 197 wrong pixels above and 264 under the picture. Now 0, at 8 sizes. Before and after, 8 times larger: `docs/plans/rlx-4/strip-before-after.png` (two rows before, two after). Inside the picture no pixel changed. A phone of 1080 pixels never had the fault, for there the picture is as wide as the screen.
- The copy now brings the licence of the toolkit, `engines/LICENSE`. It ships, in `FILES` of `sw.js`.
- Test: `tests/check.py`, part `strips`, each page at 4 sizes. With the old engine it is red 4 times, all in Pool. One planted fault more (34), and one that named a line of the old engine names the new one.
- **The record of the front, made again from this branch.** 11 of 48 runs differ, each on the screen of 1082 x 2402, the one with strips on all four sides. In 7 of them (hub, Bricks) only the sum of the calls to the canvas, for the engine gives other numbers; in the 4 of Pool also 36 pictures. Time, state, frames and vibrations are equal.
- **The tap after a quick stroke: measured, none is lost, so no code changed for it** (row 30)**.** Chromium takes a quick stroke for a throw, also with `touch-action: none`, and the next tap only stops it: after a stroke of 6 moves its `click` was missing 237 times of 240. An app that listens to `click` loses the tap (the toolkit has `noThrow()` for that). rlx listens to `pointerdown` and `pointerup`, and these come. By real touches on `main`: 173 of 173 taps and pulls did their work (hub 33, Bricks 42, Pool 63, from a game back to the hub 35), and in 48 of 48 openings the game was allowed to vibrate and the hub had its history entry.
- Test: `tests/check.py`, part `strokes`: a card opens straight after a stroke, and after a stroke in a game and the way back; Bricks takes the next finger, Pool the next pull. Four planted faults, all found: a hub that listens to `click` (0 of 24 opened; with no stroke before the tap it opens), and a hub, Bricks and Pool that leave out what comes at once after a stroke.
- **A fresh player** that had not built it sent real touches at three phone sizes, with a slow machine too. With quick strokes mixed in, nothing was lost once a game was there: hub 0 of 910 taps, Bricks 0 of 279 touches, Pool 0 of 284 pulls. It found two other losses, both on `main` too. Repaired (row 31):
  - **The hub did not hear a tap any more until a new load**, when a finger came down again while the game's page was still on its way (a double tap on a card), and then the person went back. With a page that answers 300 ms late: 6 of 6. It is the fault of row 28, in the time before the page is there. Now the frame takes no touch until then; the hub keeps the finger. After the repair: 0 of 100.
  - Such an early finger did nothing in the game until it lifted. Now the hub hands it to the game (`hand`, `hub/main.js`): heard 90 of 90 times, at full speed and 4 times slower. Before: 1 of 10 for a finger at once after the tap.
  - A game page that never comes (no answer, an error): back works and the next tap opens. The error in the hub's console is gone.
  - **In a second round** the player broke the first repair with three fingers, on `main` too: one rests on the hub, another is down in the game, back: the hub was deaf again (12 of 12). In that case Chromium tells the touch to the hub and only the pointer to the game, and the hub counted touches. It counts pointers now: 0 of 58.
  - An early finger that moved before the game was there was judged by where it was then: at the edge of the screen it was ignored, and in Pool a pull was lost (0 of 8). Now it counts from where it began.
- Tests: `tests/check.py`, part `early` (14 checks, 8 of them red without the repair) and part `fingers` (5 checks, 4 red without it). The record of the front is equal with it: no picture, no time and no vibration differs.
- **For the next worker:** a click listener in the hub or a game would lose taps. A line above the listener in `hub/main.js` says so. A part that needs `click` takes `noThrow()` of the toolkit with it.

Ruling: no `preventDefault` on `touchmove` for a loss that nobody has (cost if wrong: one line in `initPage`, `shared/pixel.js`). Ruling: the licence ships, and no test is made looser for it (cost if wrong: one line in `sw.js`).

Not verified: a phone, an emulator, the Android build; a real back gesture straight after a stroke (here `history.back()`); the live site.

## 2026-12-24: rlx on the newer engines, the emulator walk, the ready line (restructure run, row RLX-3)

Models that ran: one cloud session and one fresh player (not named here: no model name in pushed files). sw.js rlx-v37 to rlx-v38.

- **Engines** of `apcanario/toolkit` at ea899ad, with its `docs/plans/en4/rlx.patch`. `stage` draws the small picture in whole pixels of the screen, so most of `createScreen` goes; it also says if a frame is on its way and takes one back, so `shared/frames.js` goes. `haptics-native.js` sends a vibration to the Android plugin and holds the 40 ms. An old WebView (version 80) can read the engines again.
- Proof, on the record of `main` as it was: 48 runs, 43,894 frames, 286 pictures, 1,701 vibrations, all equal. 33 of 33 planted faults found.
- **The emulator walk** (`tools/android-smoke.sh`, row 26) tapped the Stack card, which version 2 took out. It now opens Pool, shoots, goes back, opens Bricks. Its judge had a second old idea: a hub that stands still. The living hub differs from itself by up to 9.0 (273 pairs of pictures, over 5 minutes of its clock), and the limit was 4, so a right walk was judged wrong. It now knows the hub by the frames of its cards, and Pool by its sand.
- **`tests/android-smoke.mjs`**, new, a part of `tests/all.sh`: the real script and the real judge on a stand-in phone (a small `adb` over Chromium). Two right walks pass (the key, the gesture; scale 7 and 8), three faults are found.
- **The ready line** (row 21): `hub/main.js` says `release: page ready` once, when the hub is first drawn.
- **The hub rests** (row 27, known fault 1 of `tests/front/README.md`): behind an open game and with reduced motion it asked for 60 frames in a second and drew none. Now it asks for none. The record of the front is made again from this branch: two lines differ, "frames asked for in one second" from 60 to 0, in the runs `hub: opens a game, back, the other, back` and `hub: reduced motion, off and on`. No picture and no vibration differs.
- **A fresh player** that had not built it played both games by touch emulation: Bricks about 1,340 hours and Pool about 350 hours of the game's own time (505,600 shots), about 1,500 real touches, 270 pictures at the ratios 2, 2.625 and 3. No ball was ever stuck. Each pixel of the picture is an even square; one strip at the edge is not (below). It found faults that `main` had too. Repaired (row 28):
  - **The hub did not hear a tap any more** when a person went back with a finger still down in a game: Chromium gives a page no pointer events after a frame is taken away under a touch. Only a new load helped. Now the game stops and is hidden, and its frame goes when the finger lifts.
  - Another finger that lifted took the tap on a card away, and a second finger on the other card won. The first finger counts now.
  - A finger that was down before the game could hear it (a slow phone) did nothing until it lifted. Its first move is its touch now (`lateFinger`, `shared/pixel.js`).
  - Pool: a shot in the 0.9 s before a new rack was wiped by the rack. A pull there is no pull now.
  - Pool: the line of aim went through a ball that touches the cue ball (70 of 505,600 shots). The shot was right.
  - A new version loaded the page again and took an open game away. It waits until the person is back at the hub.
- Tests of these with real touches: `tests/check.py`, parts `touches` and `version-bump`, and one in `tests/pool-sim.mjs`. Each fails without its repair.
- The record of the front, made again after that: `hub: the edges, the sky, two fingers` (the first finger wins) and one picture of `pool: behind another app` (a page that is left lets go of the pull) differ, and no other run.
- Found, not repaired: known faults 8 and 9 of `tests/front/README.md`. Number 9 is in the toolkit's file, which is never edited here (row 29).

Ruling: the first finger on a card wins, as in both games (cost if wrong: one line in `hub/main.js`). Ruling: a pull before a new rack is ignored, as one while a ball moves (cost if wrong: one condition in `games/pool/pool.js`). No play value of Pool changed.

Not verified: a phone, an emulator, the Android build (no Android SDK here, and the network refuses its host); if the back gesture of a real phone takes the finger away first.

## 2026-12-24: the gate paths for `engines/`, and the approved case folder (restructure run, row RLX-2)

Models that ran: one cloud session, no agents (not named here: no model name in pushed files). No shipped file changed; sw.js stays at rlx-v37.

- `.agent/gate.toml`, `force`: `engines/**` and `tsconfig.check.json`. Before, the gate ran the checks for them only because it did not know them ("not listed"), with a note. Now they are listed.
- `.github/workflows/android.yml`, `on.push.paths`: `engines/**`. Before, a merge that changed only `engines/` built no APK.
- `portfolio/case.toml` and `portfolio/case.md`: the texts that Pedro approved, byte for byte from `docs/plans/pf9b/rlx/` of `apcanario/portfolio` (8f9a22a). `portfolio/facts-allow.txt`, new: the lines of `facts-allow-new.txt` there.
- `portfolio/ledger.jsonl`, new: the file of the branch `restructure/PF2`, unchanged. Nothing else of that branch. It was built on 22 December, so it does not hold the entries since then.
- Proof: `tools/check.py` of `apcanario/portfolio` on a copy of the folder: 0 errors, 0 warnings. With one number changed on purpose (31 to 37 commits) it fails, so it does read the ledger.
- No line of the case names an app store; two lines of `[shows]` say "the store's rules" and "a store listing", and stay as approved. RLX-1 made no number of the case untrue.

Order: merge this only after the new `/method/` page of the portfolio site is live. The page that is live now quotes a sentence that this folder takes out, and the site's build stops when a quote is gone.

Not verified: the Android build started by a change in `engines/` (the paths were compared by a script); the case pages on the live site.

## 2026-12-24: rlx on three engines of the toolkit (restructure run, row RLX-1)

Models that ran: one cloud session and one fresh reader (not named here: no model name in pushed files). The app looks, moves and feels as before.

- **The proof first** (`tests/front/`, `npm run front`, a part of `tests/all.sh`): the hub, Bricks and Pool on a held clock with a fixed chance. 48 runs, 43,894 frames, 286 pictures read pixel for pixel, 1,701 vibrations. The record is of `main`, e99ef01, two times equal. 33 planted faults, all found. The seven known faults of today are in `tests/front/README.md`: named, not repaired.
- **The loose type check** (`tests/types.test.mjs`, `tsconfig.check.json`). The script of `index.html` is `hub/main.js` now, line for line but for the paths of its imports, because the check does not see a script in a page. 47 errors, all repaired with types in comments, none silenced, no fault of the app among them.
- **`engines/`**, new: copies of `apcanario/toolkit` at 10a9068 with a lock. `tests/taken.mjs` finds one that was edited here. New packages for the checks only, not shipped: `playwright-core` 1.63.0, `typescript` 7.1.2.
- **`random`**: the sand of Pool. 11 seeds by 100,000 numbers: equal (`tests/engines.test.mjs`).
- **`haptics`**: the vibration on the web. The Android plugin and its 40 ms stay in `shared/haptics.js`: the engine has no file for a native bridge.
- **`stage`**: the frames of the hub and both games. `shared/frames.js`, new, holds what the engine does not tell (is a frame on its way?) and cannot do (take one back). Not used: its `size()`, which counts from CSS pixels and would be one pixel short on a phone of 1080, and its `fps`, which lets a frame come 2 ms early.
- **Offline**: `sw.js` keeps the cache first. With the network cut, the worker of the template gives no page for a folder without its slash or for a wrong address. sw.js rlx-v36 to rlx-v37, with five new files.
- **Old files beside new ones**: 128 mixes of seven files, as a cache can give them after a deploy: all play and draw the same.
- **Cost of a frame**, processor six times slower, old and new in turns (`tests/front/cost.mjs`, middle of six): hub 2.18 and 2.51 ms, Bricks 2.11 and 2.05, Pool 3.50 and 3.24. The ranges lie over each other: no difference is shown.
- **A fresh reader** that had not built it ran 153 pairs of random steps, old against new, about 11,800 frames: no difference in play. One pair differed by a race of its own script; old against old did the same. Repaired after its report: the first visit was one step slower, so `index.html` now names all modules of the hub with `modulepreload` (with 150 ms of delay the first picture comes after 540 to 550 ms, before 554 to 557). And holes in the proof: an app that does not start counted as a found fault; no run had an error in a frame, or a turn or a change of colours behind another app; fixed waits.
- **An edge that differs:** the engine `stage` is written with `||=`, so the app needs Chrome or a WebView of version 85 (2020). By reading, the old code asked for 80. Not repaired: a copy is never edited here.
- The map of rlx's own parts, and what `stage` and the template's worker lack: `docs/plans/rlx-1/map.md`.

Ruling: `stage` is taken for the frames alone, the whole pixels stay in `shared/pixel.js` (cost if wrong: one file, `shared/frames.js`). Ruling: the hub keeps its own rule for 20 frames in a second, so that it draws the same frames (cost if wrong: one line). Ruling: packages for the checks are not a dependency of the app, so the hard rule of the README holds (cost if wrong: two lines in `package.json`). Ruling: a WebView older than 85 is not held up for (cost if wrong: the engine in the toolkit changes one line, and rlx takes it again).

Not verified: a phone; the Android build of this change; the live Pages site; a real GPU.

## 2026-12-23: the record brought up to date (restructure row CL)

Models that ran: one cloud session, no agents (not named here: no model name in pushed files).

Compared the merged pull requests and the commits on `main` since 20 December with this file and the other records. Added the entry below. Row `23-ruleset-on-main` is done: the ruleset `guard-main` is active on `main` since 23 December (read from the GitHub API: a pull request, `gate` and `guard` are required, no forced push, no deletion; no direct push was tried). `docs/NEXT.md` no longer asks for a merge or the ruleset script. `docs/PLAY.md`: two sentences that were no longer true (a push to `main`, the contact email still to replace). `portfolio/notes.md`: dated notes since 11 December. Not changed: the case in `portfolio/` (the PF2 pull request holds it). No shipped file changed; sw.js cache unchanged.

Found, not fixed: `tools/android-smoke.sh` (the manual emulator job) still taps the Stack card, which v2 removed; `docs/PLAY.md`, section 5, describes the script as it is.

## 2026-12-23: guard of toolkit v0.28.0 and v0.28.1, project template (no row)

Made by the scripts of `apcanario/toolkit`. v0.28.0 lets the check `gate` run on several machines. v0.28.1 stops a slow download and tries another server. The project template is at v0.27.0-22-g98390dc. No change of the app.

## 2026-12-23: guard of toolkit v0.27.0 (no row)

- `guard/install.py` of `apcanario/toolkit` v0.27.0. It brings `.gitleaks.toml`, a settings file of the secret scan: `tests/check.py` and `.agent/gate.toml` name it as not shipped, as `.gitleaksignore`. No app change.

## 2026-12-22: gate config, one line (no row)

- `.agent/gate.toml`: `unit.related` is set. `[unit.map]` had no command to run, and the next version of the shared gate refuses that. A plan for each kind of change stays the same.

## 2026-12-22: Restructure step P12, the shared pipeline (no row)

Models that ran: one cloud session, no agents, no separate reviewer (not named here: no model name in pushed files). Prompt: `docs/archive/2026-12-22-P12-pipeline-prompt.md`.

`apcanario/toolkit` v0.26.0 (0aaecf9), `template/adopt.py`, then its hand list.

- Template, guard (`scripts/guard/`, `gate.yml`, `guard.yml`, `dependabot.yml`, session hooks and deny rules; `.claude/hooks/print-next.sh` goes), release path (`scripts/release/`, `release.yml`), `[release]` in the profile: the version is `versionName` in `android-app/android/app/build.gradle`. `sw.js` `VERSION` is a cache name, not the app version. `code_base` 1000. `build.gradle` reads `VERSION_CODE` when it is set.
- Gate: `sh tests/all.sh` (all six checks and the new token check) runs when a change can break something; a docs-only change runs nothing. `requirements.txt` gives the runner Playwright 1.63.0 and Pillow. About 3 minutes. No nightly run.
- Board: `docs/BACKLOG.md` to one file per row in `backlog/`. Before: 20 rows (8 done, 12 proposed). After: 23 files, the 20 and three new ones (release line, signing secrets, ruleset). No line lost. 9 done, 1 ready, 12 waiting, 1 inbox.
- Tokens: `shared/tokens.css` is built and checked by `tools/tokens.mjs` (no `$TOOLKIT`); `tests/tokens.test.mjs` keeps the part for `shared/tokens.values.js`. Both built files are the same, byte for byte. The Android workflow runs both checks.
- First CI run: two findings. `android.yml`: `persist-credentials: false` on both checkouts (zizmor). `.gitleaksignore`: one line, a false alarm on the hash of `tools/tokens.mjs` in `.agent/guard.lock`.
- `tests/check.py`: the new folders and files that do not ship are named one by one; each shipped page must link `shared/tokens.css`; new part `hub-first-frame`.
- Repaired: a first frame earlier than the hub's start gave a negative clock (`index.html`, one line). sw.js rlx-v35 to rlx-v36.
- GitHub Pages serves the new root files (`.agent/`, `scripts/`, `backlog/`, `marketing/`, `requirements.txt`, `.copier-answers.yml`) as public addresses. The repo is public, and none holds a secret. The service worker caches the same files as before.

Ruling: the Android build reads `VERSION_CODE` — `release.yml` sets no `RLX_VERSION_CODE`, so a release would get versionCode 102, lower than the debug line — cost if wrong: one line. Ruling: `code_base` 1000, so a release is 2,001,000 or more — above every run number and every `android.yml` code — cost if wrong: Play never takes a lower code again after the first upload. Ruling: the phone rows wait for Pedro, the Play listing stays `inbox` (the account is on hold), L10 waits for the toolkit — cost if wrong: one word each. Ruling: the console line that `release-smoke` needs is a row, not a change here — only the named repairs may change what ships — cost if wrong: the first release pull request is red. Ruling: `[on_purpose]` `release` that `adopt.py` wrote is removed: the app is in `android-app/` — cost if wrong: none.

Not done: no release opened (`release.py open --dry-run` only); the ruleset on `main`; the four `ANDROID_*` secrets. Not verified: a phone; the Android build of this change; the live Pages site; `release.yml` on GitHub.

## 2026-12-22: Restructure step G4, the design values built from the token file (no row)

Models that ran: one cloud session, no agents, no separate reviewer (not named here: no model name in pushed files). Prompt: `docs/archive/2026-12-22-G4-token-build-prompt.md`.

`design/tokens.json` is now the one source of the colour values. `npm run tokens` (needs a toolkit clone at `$TOOLKIT`, `npm ci` there; toolkit b3b8bba) builds two committed files: `shared/tokens.css` (the toolkit's `tokens/build.mjs`) and `shared/tokens.values.js` (`tools/build-tokens-js.mjs`, no dependency). The custom-property blocks left `shared/theme.css`; the three pages link `tokens.css` before it. `shared/tokens.js` imports the values, so no colour is ever read empty; its mix amounts and layout numbers stay in it. No value changed: theme.css and tokens.js disagreed on none, and the exported sets are equal to main's, key order included. `tests/tokens.test.mjs` (from `apcanario/rdr`, with the dark at-rule and the JS values added) fails when a built file differs from the token file; it is in README "Checks", `.agent/profile.toml` and the Android workflow. Both built files are in `sw.js` `FILES` (so also in the Android app). sw.js rlx-v34 to rlx-v35.

Proof: `docs/archive/2026-12-22-G4-computed-style-proof.js`, 22 states, 375x812 and 1280x800, light and dark (88), with computed styles and pseudo-elements of every frame, canvas pixels under a stopped clock and a seeded `Math.random`, and screenshots. main twice: equal. main against the branch, and against the `build-www.mjs` copy of the branch: `diff -r` empty. Planted one step off: `sun` in `tokens.values.js` changes 66 files of the capture, `sky-top` in `tokens.css` 44. A change planted in `tokens.css`, `tokens.values.js` or `tokens.json` fails the new check. README checks: all pass, `check.py` 1061 PASS, 0 FAIL, as on main.

After a review of the same step in `apcanario/rdr`: the check compares each run of declarations sorted (a reordered token file and an alias-first one, built with the toolkit's builder, both pass), and fails when a token's `$value` and `css` spelling differ; the JS builder resolves aliases. A shared toolkit check is being written; replacing this one is one file. Service worker update tried headless with a warm `rlx-v34` cache, `max-age=600`, light and dark: the page reaches `rlx-v35`, and hub, Bricks and Pool work offline. Mixed files with no worker: new pages with old files are right (one 404); old pages with new files have no page background behind the full-screen canvas until the HTML is fetched again.

Found, not from this change, not fixed: `hub/life.js` throws (`reading 'forEach'`) when the first frame's time is earlier than the hub's start time (negative gull sprite index). Seen in some runs of the update test; with the clock shifted 400 ms it happens on every load, on main and on the branch. Listed under Proposed.

Tests changed: `bricks-sim.mjs` reads `tokens.css` where it read `theme.css`. The colour-literal check of `check.py` now exempts the two built files in place of `theme.css` and `tokens.js`, so those two are scanned; allowed in them: the COLORS key names `coral`, `blue`, `white`, and `-webkit-tap-highlight-color: transparent`.

Still typed by hand, outside the token file: the `theme-color` metas of the three pages, the two colours of `manifest.webmanifest`, Android `values/colors.xml` and `values-night/colors.xml`, the two privacy pages, `tools/rlx_art.py` (and the pictures made from it), the mix amounts and layout numbers in `tokens.js`, the 1px of `.sr-only`.

Ruling: two built files, the second one a JS module — the canvas and the Node tests need the values with no page and no wait — cost if wrong: replace one builder script. Ruling: built files live in `shared/` and are committed — Pages serves the repo root, with no build step — cost if wrong: move two files and their lines. Ruling: the copied check is extended for `@media`, the JS file and the `$value` test — rdr's check refuses at-rules and misses both — cost if wrong: none. Ruling: `tokens.css` is a `<link>`, not an `@import` in `theme.css`, so old cached HTML with new CSS has no page background for up to 10 minutes — the canvas covers it — cost if wrong: one line. Ruling: `npm run tokens` uses `$TOOLKIT`, as the media scripts do, and adds no dependency — README hard rules — cost if wrong: one line. Ruling: the hand-typed copies above stay — the step names theme.css and tokens.js only — cost if wrong: a later row.

Not verified: a phone; the Android build; the live Pages site; an update of an installed app on a phone.

## 2026-12-22: Restructure step H3, lean rows L1 to L9

Models that ran: one cloud session, no agents, no separate reviewer (not named here: no model name in pushed files). Prompt: `docs/archive/2026-12-22-H3-lean-rows-prompt.md`.

L1, L2: the claim is true (the two scripts differed only in sizes, heights and the file name). The shared code is now `tools/rlx_teaser.py`; each script is one call with its own numbers. An empty loop that drew nothing went with it. Lines: `social-teaser-post.py` 103 to 5, `social-teaser-story.py` 103 to 5, new `rlx_teaser.py` 104 (206 to 114). Both scripts run on a scratch copy of `main` and of the branch: the pictures are equal pixel for pixel, and equal the committed PNGs. No test covered these scripts before; `tests/check.py` still reads `tools/rlx_font.py`.

L3 to L7: the claim is true: no file, test, workflow or string names any of the five functions. All removed, with their section comment. `tools/rlx_art.py` 260 to 215 lines. `make-icons.py` and both teaser scripts run on a scratch copy of `main` and of the branch: all five pictures equal pixel for pixel. No test called the functions; what `rlx_art.py` still draws is covered by `tests/check.py` (icon-512 equals the Play icon, make-icons draws from `rlx_art`). The committed Android launcher mipmaps were made with these functions by code that is not in the repo; to draw them again, take `tools/rlx_art.py` from `f20cbe7`.

Ruling: delete although they may be the only written recipe for the masked launcher icons — the mipmaps are committed and git keeps the functions — cost if wrong: one `git show f20cbe7:tools/rlx_art.py`.

L8, L9: the claim is true: `index.html`, the hub, the games, the tests and the tools name neither function; `import * as S` of `sim.js` (`pool.js`, `tests/pool-sim.mjs`, `tests/check.py`) never reaches `cueBall`. Both removed, `trapOn` with its comment. `games/pool/sim.js` 302 to 301 lines, `shared/tokens.js` 272 to 270. sw.js rlx-v33 to rlx-v34. No test called them and none is needed: nothing ran them. `node tools/build-www.mjs` of `main` and of the branch differs by these three lines only. The five checks of README "Checks" give the same result as on `main` (`check.py` 1061 PASS, 0 FAIL). Hub, Pool and Bricks opened headless, light and dark, each game played for some seconds: no console error.

Left, no row names them: `TRAP_AMOUNT`, `TRAP_AMOUNT_DARK` and the sets' `trapAmount` in `shared/tokens.js` were read by `trapOn` only.

## 2026-12-22: Restructure lane 2, media kit, token pairs, lean report (no row)

Models that ran: one cloud session (Claude Sonnet), no agents, no separate reviewer.

F6: `media.toml`, `media.lock` and `package.json` scripts put the toolkit's media kit (pin 577c78d) in place of `tools/play-screenshots.py`. That script failed on main at the Catch card, after it had deleted the five listing pictures. The kit takes hub, Bricks and Pool; hub and Bricks repeat byte for byte, Pool does not (random colours and specks). Old and new side by side: `docs/archive/2026-12-22-F6-play-shots-compare.png`. No committed picture changed. `make-icons.py` (output pixel-equal to `icons/` today), the social teaser scripts and `tests/contrast.mjs` stay: the kit cannot do their work. `tests/check.py`: `package.json`, `media.toml`, `media.lock` added to SHIPPED_EXCLUDE.

Tokens: no text and ground pair exists (`theme.css` sets no `color`); `contrast.py` answers `no pairs declared`; `extract.py --check` PASS.

H2: `docs/lean-report.md`, `code_lines = 7295`, backlog rows L1 to L10. No code changed.

Rulings: the old v1 pictures stay, new shots are not committed (the Play account is on hold) — cost if wrong: one `npm run media:shots`. The kit writes into `docs/play/screenshots/` under new names — cost if wrong: one line. A Bricks shot with the ball at rest is enough (the kit cannot hold a drag) — cost if wrong: a weaker listing picture. A root `package.json` with scripts only — cost if wrong: delete it. The rows go under Proposed — Pedro orders the Queue — cost if wrong: none.

## 2026-12-22: Restructure step G2, the design values in a token file (no row)

Models that ran: one cloud session, no agents (not named, as above).

`apcanario/toolkit` `tokens/extract.py` (pin b5efe14) read `shared/theme.css` into `design/tokens.json` and `design/tokens-report.md`. `extract.py --check`: PASS. Compared by name with `shared/tokens.js`, light and dark, 44 names each: 0 values disagree. The mix amounts exist only in `tokens.js` and are listed in the report, not in the token file. `tests/check.py`: `design` added to SHIPPED_EXCLUDE. No CSS, JS or template changed; nothing reads the token file yet.

Rulings: the comparison is a section added by hand under the report — the extractor reads CSS only — cost if wrong: lost if the report is made again. Proposed semantic names not accepted — a person accepts them — cost if wrong: none.

## 2026-12-22: Restructure step D2, the standard set (no row)

Models that ran: one cloud session, no agents. Not named here: that session may not write a model name into pushed files.

The restructure run's order, Pedro away. Added: `.agent/profile.toml`, `AGENTS.md` (the router text of `apcanario/rdr`, byte for byte, the process line, pointers to the rule files here), `CLAUDE.md` (`@AGENTS.md`), `docs/NEXT.md`, `.claude/settings.json` with a SessionStart hook that prints it, `.agent/skills.lock` (no skills) and its check, and the session's prompt in `docs/archive/`. `tests/check.py`: the four new root entries added to SHIPPED_EXCLUDE, as `portfolio` was; without that the `sw.js` FILES check reports them as missing shipped files. No app file changed; sw.js cache unchanged.

Decided: no process file was made (the repo has none; its rules are in `README.md` and `docs/`, left where they are). No rule here forbids a process from outside. No CI job.

Rulings: `commands.check` is the five commands of README "Checks" — the only source — cost if wrong: a slow check. `paths.spec` is `docs/V2.md` — README names it the v2 spec — cost if wrong: one line. `docs/NEXT.md` says nothing is queued — the Queue is empty — cost if wrong: none.

## 2026-12-20: Privacy policy names the v2 games (no row)

Models that ran: Claude Opus 5.5, a chat in the Learning Project, no agents. Pedro's direct order.

`privacy-policy.html` and `docs/play/privacy-policy.html` named the v1 games (Bricks, Catch, Putt, Stack). They now name what v2 ships: Bricks and Pool (`games/bricks`, `games/pool`, `hub/cards.js`). Pedro said "catch and billiards" on 20 Dec 2026; the code has no Catch since v2 (archived at tag `v1`), so the policy follows the code. Not changed: `docs/play/listing.md` still describes the v1 games; it is rewritten when the store listing is made.

## 2026-12-20: Contact email in the privacy policy (no row)

Models that ran: Claude Opus 5.5, a chat in the Learning Project, no agents. Pedro's direct order (set up Google Play).

`CONTACT_EMAIL` in `privacy-policy.html` and `docs/play/privacy-policy.html` replaced with pedro.canario.92@gmail.com (his secondary address, his choice). The same upload key now signs rlx, esc and rdr (`pedro-upload`); Pedro set the four RLX_* secrets with a script. Not changed: the policy still names the v1 games (Catch, Putt, Stack); Pedro decides.

## 2026-12-11: PF3 portfolio folder rewritten to the new shape (portfolio row T3c)

Models that ran: Fable 5.2 (claude-fable-5-2), one design chat in Pedro's Learning Project, no agents, no separate reviewer.

Pedro, 11 Dec 2026: "Let's do the rest of the projects before going back and reviewing". `portfolio/` rewritten to the portfolio's new shape and tone (`docs/CONTRACT.md`, `docs/TONE.md` at b1034be): `why` unchanged (the passage); `[outcome].use` is Pedro's line, dictated 11 Dec, cleaned of voice-to-text noise and approved by him; four calls (three key), three changes of course, result, learned, next; `case.md` 133 words and six shots (no new capture: no shipped file changed since 27 Nov; the two mockups scaled to 720 px). Decided: `[[checks]]` and `[shows]` kept (the portfolio's habit G and its home tiles read them). Rejected: keeping the ten decisions with verdicts, the "Where it went wrong" section and the three other diagrams (the new shape has no place for them; all are in `docs/archive/2026-12-11-portfolio-before-t3c/`). Report: `docs/archive/2026-12-11-t3c-portfolio-rewrite.md`. No shipped file changed; sw.js cache unchanged.

Checks: portfolio `tools/check.py` on the folder 0 errors, 0 warnings; `tests/check.py` 0 failures; the four Node tests pass. Not checked: the rendered pages by eye; v2 on a phone (the backlog's phone rows stand).

## 2026-12-06: Record rule

Models that ran: Claude Opus 5.5, the ram design chat in the Learning Project, no agents.

Pedro, 6 Dec 2026, standing for every project in the Learning Project: record everything. README.md gets a Record section: every session and every change gets an entry here in the same commit (what was done, decided, rejected and why, models that ran); every artifact a chat produces is saved dated under `docs/archive/`, never edited or deleted; every session prompt carries the rule as a RULE line after its clone line. Docs only; no session was running here.

## 2026-11-30: PF2 the opening passage

Models that ran: Sonnet 5.5 (claude-sonnet-5-5) main chat of the portfolio's Bundle 10, no agent wrote a word. The portfolio backlog specifies a design chat with no agents for this row; it ran as a Sonnet main chat on the user's starter, with one fresh Opus 5.5 reviewer that read the change against the record (all clauses held; no finding on the story).

Pedro, 29 Nov 2026 (opening passages, `apcanario/portfolio` `docs/NARRATIVE.md`): `portfolio/case.toml` `why` is the rlx passage, copied byte for byte; `summary` cut from 29 to 19 words by deletion, to the result. Removed: "I defined a game by what it refuses to have," (the first letter of the rest is capitalised). Dated line in `portfolio/notes.md` with the old `why`. Nothing else in the folder changed; no shipped file changed.

Not checked: the rendered brief by eye (Pedro's call); the rest of the story against the new passage (X50, X55 of the portfolio backlog are for rlx's design chat; X55 asks each N3 row to cut the Problem opener, `case.md` line 3, which repeats the passage, but this row's rule is that nothing else changes, so it was not cut). The reviewer notes the passage can be read as the research leading to the cuts; in `case.md` Pedro made them himself.

## 2026-11-27: PF1 portfolio folder

Models that ran: design chat Fable 5.2 (claude-fable-5-2), no other agents, no separate reviewer.

Pedro: create the portfolio folder here so the portfolio site (`apcanario/portfolio`) fetches this project's case study by itself. Added `portfolio/`: `case.toml` (facts, four stats with their sources, outcome, orchestration, checks, ten decisions in review: six held, four that need work), `case.md` (the story as on the hand-built portfolio page, written from the RLX Build Plan's case study tab and the case study notes below, updated for v2), `notes.md`, four diagrams (the screens, the feature gate, the tuning rule, the run loop) and ten shots (v2 hub, Bricks and Pool captured from this build in headless Chromium at 360 by 640; v1 screens and the teaser from docs/play and docs/social; two design mockups). README: a Portfolio section with the rule that a row changing anything stated in `portfolio/` updates it in the same commit, and fetch and rebase before every push. tests/check.py: `portfolio` added to SHIPPED_EXCLUDE (the folder is not in sw.js FILES and is not shipped). No shipped file changed; sw.js cache unchanged.

Not checked: the story's quotes against the original chats (taken from the records named above); the v2 part of the story, which is a sketch for the design chat to write.

## 2026-11-27: Pool cue ball told apart

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5), no other agents.

Pedro: object-ball colours mix with the white ball. Object balls no longer use the two palest brick rows (pink 6, pale blue 8); the cue ball keeps its foam fill but its edge is now keel-dark (was coral, the same family as the red balls), in the game and on the hub card. sw.js rlx-v33. Suite 0 failures. Judge on the phone.

## 2026-11-27: Living hub

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5), no other agents.

Pedro: the home page should be animated and cozy. New `hub/life.js`, 20 fps loop in the hub only (paused while hidden or a game is open; still under reduced motion): clouds drift, two gulls and a sailboat cross the sky and horizon, sea glints shimmer, cards ride a 1 px swell (hit areas fixed), Bricks card has a bouncing ball with trail, a following paddle and a small bird, Pool card a cue ball rolling to and fro and a crab on the sand. No text, nothing stored. The checks run in reduced motion (still picture, as before); new `hub-life` check covers motion, fixed hit areas, pause and still. sw.js rlx-v32. Suite 0 failures. Not seen on a phone: pace, battery, whether it is too busy. No dolphin or stars twinkle.

## 2026-11-27: Pool feel (less thumb, longer roll)

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5), no other agents.

Pedro: less thumb needed, balls a little more fluid. `pullCapPx` 30 → 20 (full power at 15 percent of the width instead of 22), `decel` 45 → 38 (a full-power shot rolls about 1180 px instead of 1000). `launchSpeed` and the curve unchanged. pool-sim's pullShot checks follow the cap; docs/V2.md and the BACKLOG phone rows carry the new values; sw.js rlx-v31. Check suite 0 failures. Still to judge on the phone.

## 2026-11-27: RLX v2 (archive, strip, Pool, hub)

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5), no other agents, no separate reviewer.

Archive: branch `archive/v1` at `b8209ba` is on the remote. The annotated tag `v1` could not be pushed (the session's proxy refused tag pushes and the GitHub API write); proposed in BACKLOG.

Stripped: Catch, Putt, Stack and Glide, their tests, their style references and PLAN.md (the spec is now docs/V2.md); README rewritten; android versionName 2.0, versionCode offset 101 (workflow and check.py followed); CI's Node test list. The first push of this section went red on CI because the workflow still ran the deleted tests; fixed in the next commit.

Pool: `games/pool/sim.js` (no DOM, no imports; 120 Hz step, sub-steps of at most 1 px, pockets before cushions, the cue ball and rack timers in sim time, the stuck rule), `pool.js` (drawing, the thumb, haptics; one CONFIG block), `index.html`. Shot: `pullShot` as in Putt but power = (pull / 30) ^ 1.5, the pull ring drawn as Putt's with coral rings. Differences from the spec text, stated plainly: the drawn ball is 9 px across with sim radius 4 (contact distance 8), so rim pixels of touching balls can overlap by 1 px; the aim guide and the struck ball's line are in `ink`, the pull ring in `coral`; guides ignore pockets (they end at the first ball or cushion).

Contrast (spec §4): every object ball's fill or edge, the cue ball's edge, and the pocket ring measured on the sand in both themes. Balls (edge = `line(fill)`): worst 4.06 light, 4.22 dark. Cue edge `line(coral)`: 5.11 light, 3.50 dark. The pocket ring failed in light (foam on sand is 1.16): new token `poolRing`, foam moved 0.70 toward `edgeTarget` = #A17588, 3.23 on the sand; dark keeps foam (10.48). `poolRing` is in tokens.js and theme.css; nothing else added or removed there.

Hub: two cards in one row, Bricks left and Pool right; the Pool card is the sand, a 3 px cushion band, two pockets, a small rack and the cue ball. The four other cards' parts and helpers only they used are gone from hub/cards.js.

Tests: tests/pool-sim.mjs (26 checks, the spec's list; "total speed never rises" is measured as total kinetic energy, since the sum of plain speeds can rise in a glancing hit with no energy gained). tests/check.py pruned by deletion of the four games' parts, hub expectations changed to two cards, theme switch and play checks left to Bricks only (Pool's live switch, light and dark screenshots, contrast, play and storage are in `run_pool`). `run_pool`: opens from its card and closes on back, a real touch pull shoots (10 ms release tick), a full game with shots planned by the page's own sim.js ends in a new rack (15 shots in the run), nothing stored, no text, no console errors.

Confirmed headless only (Chromium with touch events, Node). Not confirmed on a phone: the feel of pull length, break strength, roll length and pocket size, haptics told apart, the two-card hub and dark on the device (Proposed rows).

## 2026-11-25: H1 shell and hub

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by the builder agent, Opus 5.5.

Built: shared modules (tokens, theme.css, pixel font, pixel canvas and scene, haptics, store, settings), hub with RLX wordmark, BRICKS tile and SOON tiles for CATCH and STACK, HAPTICS ON/OFF setting with test tick, Bricks placeholder with back control, manifest with 192, 512 and maskable icons, cache-first versioned service worker (now rlx-v2), README, headless test suite tests/check.py (97 checks).

Review findings and fixes (reviewer found no blockers):
1. should-fix, slash-less /games/bricks blanked under the service worker: now redirected to the slash URL. Fixed.
2. should-fix, tiles hid the sun on short screens: tile sizes step down, tiles never start above H/2, tests check the top edge. Fixed.
3. nit, landscape or small windows broke the layout: scale now steps down until logical height is 240 or scale is 1. Fixed.
4. nit, tile labels at different sizes: one shared label-box function, equal sizes asserted. Fixed.
5. nit, test gaps: assertions added or replaced, run again with Cache-Control max-age=600. Fixed.
6. nit, inconsistent font corner rounding: one rule for every glyph, enforced by a test, icons regenerated. Fixed.
7. nit, tools/ and tests/ and the canvas.dataset test hooks sit outside PLAN §4: accepted, documented in the README; proposed as X1.
8. nit, BACKLOG and CHANGELOG not yet closed: closed in this entry.

Not verifiable headless: real home-screen install, standalone and portrait launch, the Android back gesture and real haptics on a device. Proposed as X2.

Deferred: nothing else.

## 2026-11-25: B1 Bricks

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by the builder agent, Opus 5.5.

Built: Bricks in full per PLAN §6: 7 x 9 field with endless refill and the 12-row cap, 95 px/s ball on a fixed 120 Hz swept physics step (physics.js, no DOM), paddle angles and the 20 degree floor, miss splash and 600 ms respawn, relative drag at 1.2, pause on lift with thumb ring, 250 ms resume, full-state save and restore, haptics 8 and 16 ms with the 40 ms limit, all-time score, particles and trail off under reduced motion. Tests: tests/bricks-sim.mjs (134 checks, includes the 10-minute run) and Bricks checks in tests/check.py (134, all H1 checks kept). Service worker cache rlx-v4.

Review findings and fixes (no blockers):
1. should-fix, a paddle sliding into a deep ball let it sink through: ball is snapped up and bounced or pushed out sideways, tested with jitter and flick thumbs, 200 trials each. Fixed.
2. should-fix, a still thumb gave an endless vertical loop popping nothing: serves alternate 10 degrees off vertical and a growing nudge breaks a loop of 3 launches without a pop; still-thumb tests added. Fixed.
3. nit, two fingers doubled paddle speed: first finger drives. Fixed.
4. nit, paddle could bounce the ball during the resume wait: no catch or tick unless running. Fixed.
5. nit, score small against the reference: kept, PLAN says quiet. Proposed as X4.
6. nit, weak assertions in check.py: score check, 40 ms claim and swept brick check corrected. Fixed.
7. nit, stale placeholder label. Fixed.
8. found while fixing, a ball wedged between wall and paddle side bounced forever: wedge escape added and tested. Fixed.

Not verifiable headless: fps on a device, whether the 8 and 16 ms ticks feel different, touch feel, a real app kill, safe-area insets, the back gesture in play, how the fading row looks.

Deferred: device pass and tuning (B2); PLAN §4 and §6 amendments (X1, X3); score size (X4).

## 2026-11-25: plan bundle: evidence section, wind-down rules, rows B2 and C1

Models that ran: written in the design chat on Fable; applied to the repo in a docs-only session by Sonnet 5.5 (claude-sonnet-5-5), no agents. No code changed.

Changed: docs/PLAN.md replaced with the bundle's version (new sections 2a evidence, 2b wind-down rules, 6a row B2, 6b row C1; Bricks ball speed now follows the pace; P2 Stack reworded). docs/style-reference-catch.jpg added. BACKLOG: B2 (wind-down rules in Bricks) and C1 (Catch) added to the Queue; P1 and P4 removed from Parked (P1 is now C1, P4 is replaced by the sunset exit ramp in B2); P2 reworded, P3 kept.

Renumbered: the existing Queue row B2 (real-device pass of B1 and tuning) is now B3, because the plan's B2 is the wind-down row. The B1 entry above still calls it B2. Proposed rows X1 to X4 untouched.

## 2026-11-25: B1a Bricks haptics bug

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5); builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; doc fixes applied by the main chat, Sonnet 5.5.

Diagnosis (headless Chromium 158 through Playwright, real navigator.vibrate kept, input as CDP touch events, state read over CDP without a user gesture):
1. vibrate called with no user activation: ruled out for the normal path, ruled in for one edge. Chrome gates navigator.vibrate on sticky activation; for touch only pointerup/touchend grants it, not pointerdown or touchmove. Observed: Bricks loaded directly has no activation, vibrate(8) returns false and Chrome logs "Blocked call to navigator.vibrate because user hasn't tapped on the frame or any embedded frame yet"; a touch drag ending in touchend grants it (touch-action none on the canvas, so no pointercancel; preventDefault on pointerdown does not stop it); a tap on BRICKS in the hub carries activation into Bricks (same-origin navigation from a tap), vibrate(8) returns true and nothing is logged. Two real holds after the tap: 4 calls each, all returned true, both 8 and 16 ms. Edge: a Bricks page loaded without that tap (direct URL, reload, Chrome reloading a killed tab) is silent until the first lift. Proposed as X6.
2. Hub test tick: works. testTick() runs in the pointerup handler (index.html), which is itself an activating event; headless it returned true. Bricks calls tick() from pointermove and from the rAF physics loop, which rely on sticky activation; that holds after the hub tap or the first lift.
3. Setting read: ruled out. shared/settings.js reads rlx.v1.settings from localStorage on every tick, default haptics true, a non-boolean falls back to true.
4. 40 ms limiter: ruled out. shared/haptics.js uses performance.now() for both the stamp and the check; the rAF timestamp is not used. A tick inside 40 ms of another is dropped by design (PLAN §6); paddle and brick events are far apart in time (the ball has to travel between them), and headless play produced both lengths.
5. Pause or running gate: ruled out. Paddle ticks in pointermove fire only when mode is running, which is when the finger is down and play is live; brick and paddle events from P.step are handled in the same frame they are produced, inside the running branch.
6. Stale service worker: ruled out in the code, open on the device. sw.js is cache-first under rlx-v4, FILES holds both shared/haptics.js and games/bricks/bricks.js, both are cached together under one version. Earlier builds (up to rlx-v4) may have run on the phone: a stale worker updates after one launch and takes effect on the next, so a phone that has been opened only once since the last deploy can still run old files. Not ruled out for the device; X5 covers it.
Also found: the existing Bricks checks in tests/check.py cannot see the activation gate (vibrate stubbed, mouse input, page.evaluate runs as a user gesture). Proposed as X7.

Cause: no code defect found that explains haptics never firing. On the normal path (hub, tap BRICKS, play) the code calls navigator.vibrate with 8 and 16 ms and Chromium accepts every call. The cause is most likely on the device; this is not proven.

Fix: none. No code change, no test, no service worker bump; cache stays rlx-v4.

Not verifiable headless: that Chrome for Android carries activation across the hub tap as desktop Chromium does; the phone's vibration settings, ringer or Do Not Disturb mode, battery saver; whether 8 and 16 ms pulses are strong enough to feel on his motor. Pedro's check is X5.

Review (reviewer found no blockers; verdict accept):
1. should-fix, item 6 said the repo has one commit, so no older code could be served; false (the clone is shallow and earlier builds shipped). Restated above. Fixed.
2. should-fix, X5 lacked a stale-worker step: it now says to close and reopen RLX twice before testing. Fixed.
3. nit, activation carry-over across the hub tap on Chrome for Android (as opposed to desktop Chromium) is unverified: stated above.

Device check (Pedro, 2026-11-25, after the build): haptics work on his phone. No code was changed, so the earlier silence was a phone or load-path matter, most likely the X6 case (page opened without the hub tap) or a stale worker; the exact cause was not pinned down. X5 is closed.

Deferred: X6 (silent first hold after a load without a tap), X7 (a test that sees the vibrate gate).

## 2026-11-25: B2 wind-down rules in Bricks

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5); builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by a second Opus 5.5 agent (claude-opus-5-5).

Built:
- shared/session.js (new, shipped): the one session clock for all games, counting active play only, saved under rlx.v1.session with the time of the last active play, reset after 5 minutes without play; the SESSION block (ramp 10, slowdown 2, reset gap 5 minutes, 10 scene steps, stars from step 8); phase, step and slowdown helpers.
- shared/tokens.js and theme.css: dusk tokens (sky #CDB8E0 #F0A9A6, sea #6FA3C4 #5F93B8 #5083AB, star #FFFFFF) and scenePalette, a flat mix per step.
- shared/pixel.js: drawScene takes the phase and draws it in flat steps: sky and sea bands toward dusk, the sun sinking below the horizon, white stars in the last three steps.
- Hub: draws the phase of the saved clock, never advances it, shows sunset after the reset gap and redraws at that moment if left open.
- Bricks: hidden pace (80 to 125, start 90, +1 per paddle return, -12 per miss, applied only at a paddle bounce or a new serve), the dusk slowdown (ceiling 125 to 80 over minutes 10 to 12, passed into physics.js as ease), the clock reset back to 90, the rally number under the score in the same blue (not saved), the scene redrawn when its step changes. State version 2 adds pace and speed; a B1 save gives a fresh field with its score kept. Haptics path untouched.
- Tests: tests/bricks-sim.mjs 210 checks (was 134), including the 15-minute run with misses (speed 80 at the first bounce after minute 12, 723.2 s) and the readability check; tests/check.py 152 checks (was 134), all passing. Service worker cache rlx-v6, shared/session.js added to FILES. README layout and tests text updated.

Readability (CIE76 delta E in CIELAB, threshold 10, each foreground against the scene colours under it, sunset and all 10 steps): passes on H 300 (both test phones, weakest 13.6) and H 330. On H 240 one pair is under: brick row 7 #FFB2C4 on sky band 7 at step 10, 9.99. Proposed as X9; no change made, PLAN fixes both colours. In the browser at 360x800 full dusk, each brick row, the paddle, the ball and the rally keep their token colours, weakest 16.4 against the sky beside them.

Not verifiable headless: whether the pace change is noticeable (PLAN says it should not be), how the dusk looks on the phone's screen, real 12-minute sessions across app kills, Date.now jumps on the device.

Review findings and fixes (no blockers; verdict accept):
1. A new serve could start slightly above the falling ceiling: spawn used the pace clamped at the miss 600 ms earlier, so a serve just after minute 12 flew at about 80.2. physics.js now clamps the pace to the ceiling at the serve (ease passed into spawn). New sim check: a serve after minute 12 flies at exactly 80; it fails with the clamp removed (80.1125). Fixed.
2. A device clock set backwards was never stale, so the 5-minute reset never fired. isStale in shared/session.js now also treats now earlier than the last active play as stale. Two new sim checks; both fail without the fix. Fixed.
3. Weak tests. The sim check for paused time now drives the clock as the loop does (90 s of 120 Hz steps, 4 minutes paused, 30 s more: 120 s); it fails if paused wall time is counted. New browser check: hidden 3 s with the finger up, the saved clock stays the same. The rally browser check now asserts +1 at each paddle return and 0 at a miss through the test hook. Fixed.
4. Bricks left paused over 5 minutes shows the old scene until the next touch; documented in X8(g). Deferred.
5. A ball restored mid-flight gives 91 at its first bounce; X8(c). Deferred.
6. The saved pace is kept when Bricks is reopened within 5 minutes, while PLAN §6 says a new launch starts at 90; X8(b). Left for Pedro's veto.

Deferred: X8 (PLAN amendments for the choices made where it is silent), X9 (brick row 7 at full dusk on the smallest screen).

## 2026-11-25: C1 Catch

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5); builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by a second Opus 5.5 agent (claude-opus-5-5).

Built:
- games/catch/ (new, shipped): index.html, catch.js (drawing, input, pause and save, haptics; the CONFIG block at the top holds the pace gains and losses, fall-speed and spawn-gap ranges, nasty interval, tap thresholds, pause grace, fish speed and haptic lengths), sim.js (no DOM, no imports: the 120 Hz simulation, the input state machine, the sprite masks). A boat (24 x 7 coral hull, mast, cream sail) on the horizon catches 8 kinds of 7 x 7 warm things falling at 32 to 48 px/s with a 3 px sway, one every 1.7 to 1.1 s within 70 px of the last, at most 3 in the air. One blue spiky nasty every 20 to 30 s at 30 px/s; a tap (under 200 ms, under 4 px) sends a 9 x 5 fish up at 220 px/s that eats it before it lands, or a hop with no nasty. Uneaten nasties rock the boat or ink the sea. The rare treat on a parachute sets off a gull, a dolphin or a sun glint. Pace 0 to 1 (start 0.3, +0.02, -0.15), applied only to new spawns, ceiling falling to 0 over minutes 10 to 12 of the shared session clock; dusk scene by the shared drawScene. Count (all-time) and run on the HUD; eaten stored, not shown. 400 ms pause grace, 250 ms resume, save on pause, hide and pagehide, restore paused. Haptics through shared tick() only: catch 8 ms, bite 16 ms. Bricks and shared/ unchanged.
- Hub: CATCH tile active; STACK stays SOON.
- Tests: tests/catch-sim.mjs (new) 172 checks, including the 15-minute run on four screen heights; tests/check.py 205 checks (was 152), including Catch played with CDP touch events; tests/bricks-sim.mjs 210 checks unchanged; all pass. sw.js FILES adds games/catch/ and its three files; cache rlx-v8. README updated.

Readability (CIE76 delta E in CIELAB, threshold 10, each sprite's edge colours against the scene colours under them, sunset and all 10 steps, logical H 240, 240 with a 10 px inset, 300 and 400): every pair passes. Weakest: item tiny sun outline #CCAEA7 on sky band 7 at step 6, H 240: 11.33; boat sail edge 14.07; fish 16.45; nasties 36.94; count 36.94. The sail's cream fill inside its edge is under 10 on 40 of 84 pairs (X11).

Not verifiable headless: whether the pace change or the dusk slowdown is noticeable, tap versus drag feel with a real thumb, catch and bite ticks told apart by feel, Chrome's vibrate gate (the browser checks stub navigator.vibrate and read state with page.evaluate, a user gesture), fps on the phone, a real app kill, the back gesture during play.

Deferred: X10 (PLAN amendments for the choices made where it is silent), X11 (sail fill), X12 (device pass of C1).

Review findings and fixes (no blockers; verdict fix):
1. should-fix, 5 fish break restore: rapid taps filled 4 hops and a leap for a nasty made 5, which restore() refuses as corrupt, so a kill and reopen lost the scene. Hops now stop at 3, so a leap always has a slot; X10 (f) updated. New sim checks: 4 rapid taps, a nasty, a tap, then save and restore give the same scene; both fail without the fix (5 fish up). Fixed.
2. nit, the tiny sun read spiky like the urchin (corner rays). New mask: a disc with four short stubs, still 7 x 7 with its outline; perimeter squared over area 31 (was 52), the shape check unchanged. Fixed.
3. nit, unlocked kinds lived only in the game state, so a corrupt save reset them to 2. A fresh or rebuilt scene now takes 2 plus one per 40 stored catches, up to 8, as fish kinds come from eaten; X10 (g) updated. New sim checks, including a corrupt save with 500 catches giving 8 kinds; they fail without the fix. Fixed.
4. nit, nasty and treat spawns moved the 70 px reference, so consecutive items were over 70 px apart in about 1 percent of spawns. Only normal items move it now; the 15-minute runs check consecutive items within 70 px and each nasty and treat within 70 px of the last item (fails on all four heights without the fix); X10 (b), (d) updated. Fixed.
5. nit, the haptics block in tests/catch-sim.mjs re-implements handle() rather than running it; real ticks are covered in tests/check.py. Deferred.
6. nit, no test would notice the resume delay cut below 200 ms. New sim checks: resumeDelayMs longer than tapMs in CONFIG, and a touch that begins while paused, lifted after 0 to 500 ms, never fires a fish. Fixed.

Accepted by the reviewer: the 50 ms bite hold (X10 (a)) and the sail's cream fill (X11).


## 2026-11-25: B4 contrast pass

Pedro: "make sure colors are visible. It's pastel but contrast is important". The look stays pastel sunset, rounded 8-bit, pink. The token values below override PLAN §3, §2b and §6b where they differ; PLAN.md is unchanged (X15).

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5); builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by a second Opus 5.5 agent (claude-opus-5-5).

Measured first (old tokens, all 11 states, logical H 240, 240 with a 10 px inset, 300, 400): against the dusk sky (luminance about 0.5) no pastel or mid coral fill reaches WCAG 3:1. Before: paddle 1.72, ball 2.66, score 2.78, wordmark 1.79, back card 1.01, pause ring 1.69 (white on the sunset sea), haptics toggle 1.26; brick row 7 delta E 9.99, sail fill 0.00 (the sun's colour), tiny sun outline 11.33, the SOON tag's white lettering 2.25.

Standard (tests/contrast.mjs, enforced in all three suites; every pair it names passes, with no exception; what still sits outside it is listed under Deferred):
- (a) Lettering, the ball, the paddle, the boat hull, keel and mast, and every control (back control, pause ring and chevrons, hub tiles, haptics toggle): WCAG contrast ratio >= 3 against every scene colour behind it (sky bands, sea bands, inked sea, sun, clouds) at sunset and all 10 steps. A shape or control passes a background when its fill or its 1 px edge all round clears it (as WCAG 1.4.11 counts a boundary). Small lettering (size 1: score, rally, count, run, SOON, HAPTICS) >= 4.5, glyph colour alone; outlined lettering (the hub tile labels) against its outline, 4.5 at size 1 and 3 at larger sizes. The hull's rows below the horizon are drawn in the keel colour and measured against the plain sea bands, the inked sea band 1 and the sea's pale dashes (the hull reaches at most 3 rows below the horizon, all in sea band 1).
- (b) Bricks, things to catch, nasty ones, fish, sail and jib, and three effects (review): the sky-event glint (on the sun, or the sea's top band), the spray under a leaping fish (open sky, sun, clouds, the sea's top band) and the ink cloud (against the sea band it darkens): CIE76 delta E >= 20 against every scene colour behind them, fill or 1 px outline. Brick fills alone (bricks have no outline). The sail's fill alone too.
- (c) The nine brick colours pairwise delta E >= 8.
- Logical heights 240 (with and without a 10 px top inset), 300 and 400; the hub on real layouts at 360x640, 360x800 and 360x1067 (scale 8).

Token changes (the recorded deviation from PLAN §3; scene tokens unchanged: sky, sun, cloud, star, sea, dusk; coral unchanged):

| Token or use | Old | New |
| --- | --- | --- |
| blue (ball, nasty ones, dolphin, bits) | #4A6FA5 | #436495 (10 percent toward black) |
| ink (new): score, rally, count, run, back chevron and edge, SOON tag, toggle, pause ring's outer ring and chevron outline | the blue #4A6FA5 | #30486B (the blue 35 percent toward black) |
| brick row 7 (and the pearl) | #FFB2C4 | #FFA2CE |
| card (new name): back control, SOON tag fill | literals #A0D0E8 and #78B4D8 | #A0D0E8 |
| sail (new) | cream, the sun token #FFF4D6 | #A0D0E8 |
| edge (new): 1 px all round, EDGE_AMOUNT 0.7 toward #783C5A | none (items and fish: shade, 0.38) | paddle, hull, mast, hub tiles, wordmark outline, outlines of things to catch and fish, sail and jib edges; coral's edge #9C455E |
| jib | brick row 5 #FF96B2 | brick row 6 #F57DA8 |
| hub tile lettering and chevron | sun #FFF4D6 | white #FFFFFF |
| STACK tile label and edge | #F78E90, no edge | coral's edge #9C455E |
| haptics toggle | on: blue body, white text; off: #C5E5F1 body, blue text | on: ink body, white rim and text; off: white body, ink rim and text |
| pause ring | white ring, white chevrons | white ring in a 1 px ink ring, white chevrons in a 1 px ink outline |
| keel (new, review): the hull's rows at and below the horizon | coral and its edge #9C455E | #241E38 (deep plum) |
| glint (new, review): the sky-event glint and the spray dots | white #FFFFFF | #FFA2CE (brick row 7's pink) |
| inkCloud and INK_CLOUD_AMOUNT (new, review): the ink cloud | the blue's shade #57557F mixed 0.35 into the sea | #483080 mixed 0.45 |
| hub tile labels (review) | white with a 1 px drop shade | white in a 1 px outline of the coral's edge #9C455E, no drop shade (as the wordmark) |

Weakest pairs after (with the review fixes): (a) pause rings, chevrons and the haptics toggle on sea band 2 at step 9, 3.11; ball on sky band 10 at full dusk, 3.13; paddle, hull, mast and tiles by their edge, 3.19; keel on the inked sea band 1 at full dusk, 3.25; wordmark by its outline, 3.32; small lettering 5.04; tile labels against their outline 6.13. (b) ink cloud on sea band 3 at full dusk, 20.85; spray and brick row 7 on sky band 5 at full dusk (H 240), 21.24; brick row 5 21.41; brick row 9 21.65; tiny sun 27.62; sail fill on the sun 37.20; glint 45.50. (c) rows 1 and 2, 10.11; row 7 against row 5, 11.30.

Built:
- shared/tokens.js and theme.css (mirrored): the values above, edge() and EDGE_AMOUNT. shared/pixel.js: pixelBody takes a rim (the edge all round inside the same w x h, so sizes and hit areas are unchanged); the back control in card and ink; no colour literals left. shared/font.js: drawFitted takes an outline; drawTextOutlined.
- Hub: wordmark outlined (its box 1 px taller and higher, the letters where they were), tiles edged with white lettering, STACK edged and lettered in the coral's edge, the SOON tag in ink on the card, the toggle in ink and white.
- Bricks: paddle edged, score and rally in ink, pause ring and chevrons in ink and white. Catch: hull edged, mast in the edge, sail and jib as above, sprite outlines in the edge, count and run in ink, pause ring in ink and white. Physics, pace, clock and haptics code untouched.
- Tests: tests/contrast.mjs (new, not shipped); the readability blocks in tests/bricks-sim.mjs (230 checks, was 210) and tests/catch-sim.mjs (186, was 172) replaced by the standard at all 11 states and the four heights, plus checks that the games draw with the measured colours, the pixelBody rim, the brick pairwise check and a theme.css mirror check; tests/check.py (238, was 205): the hub standard at three heights, the drawn colours of the hub, Bricks and Catch at sunset, step 5 and step 10, Bricks at dusk against the standard (rally in ink). With the old token values every new standard check fails (bricks-sim 13, catch-sim 13, the browser checks 16 with the old values under the new names). All three suites pass; check.py passed twice in full.
- Service worker cache rlx-v9 (rlx-v10 after the review fixes). README updated (token note, test text).
- X9 (brick row 7 at dusk) and X11 (the sail's cream fill) are resolved by this row and removed from Proposed.

Not verifiable headless: real screen brightness, outdoor glare and OLED rendering on Pedro's phone; whether the edges and the ink read as too heavy for the pastel look (X17).

Review findings and fixes (verdict fix):
1. Hull keel (should-fix), fixed. The hull's rows in sea band 1 failed the standard: its edge #9C455E there was 2.90 down to 2.25 on the plain sea from step 5 and 2.36 down to 1.66 on the inked dusk sea; its delta E against band 1 was 50 to 68 (the 76 in X14 and in the catch-sim log line was the coral fill's, not the edge's; both are gone). The hull's rows at and below the horizon are now redrawn, same stepped shape, in the new keel #241E38: 3.25 on the inked sea band 1 at full dusk, 9.46 on the sunset sea, at least 3.93 on every plain sea band at all 11 states. Against the inked sea bands 2 and 3, where the hull never reaches, it would be 2.55. The hull now meets (a) everywhere, no exception.
2. Hub tile labels (nit), fixed. White on coral was 3.30:1. Active tile labels are now white in a 1 px outline of the coral's edge, as the wordmark: 6.13 against the outline. The outline takes the place of the drop shade, so the label sizes are unchanged (2 on the test phones, 1 at logical H 240); labelSizeFor counts the outline, and the labels fit their boxes. At size 1 the outline fills the 1 px gaps between letters, so the label reads as white on a plum band. The wordmark's 1 px growth leaves the tiles at or below H/2 (first tile at 120, 152 and 252 for H 240, 300 and 400; the wordmark ends at 41).
3. Sampled label pixel (nit), fixed. tests/check.py no longer measures the tile label with a constant: it samples the drawn glyph and outline pixels from a screenshot at three heights and measures those.
4. Effects (Pedro wants everything visible), fixed. Glint and spray: #FFA2CE (white was delta E 16.25 on the sun, 0 on a cloud, 8 on the pale sky); now at least 45.50 (glint) and 21.24 (spray). Ink cloud: #483080 mixed 0.45 (was the blue's shade mixed 0.35, 7.45 to 16.41 from the sea); now at least 20.85. tests/catch-sim.mjs measures all three at all 11 states and four heights, and tests/check.py samples the keel, the inked sea and the glint as drawn at sunset, step 5 and step 10 on three heights. With the old values restored temporarily (keel #9C455E, glint white, ink cloud #57557F at 0.35, labels with the drop shade), catch-sim failed 8 checks and check.py 23 (the catch-sim run, the bricks-sim run on its theme mirror check, 6 hub label checks, 15 Catch ink and glint checks; white on the dusk sea passes); restored, all pass.
5. X13 flake, fixed. The failing check was '[catch 360x800] haptics off: zero vibrate calls over 0 catches and a bite': no catch came in the 6 s tracking window. The haptics-off check now seeds the save with a thing just above the deck over the boat and a nasty in the air, holds until a catch and a bite (polled, 10 s each), and needs at least one of each, so the zero-calls check cannot pass on no events; the 8 ms catch-tick check tracks until a catch (at most 30 s).
Reviewer's note, kept: the pause ring, chevrons and haptics toggle pass by their fill; X17 (the phone check) stays.

Suites after the review fixes: bricks-sim 230 checks, 0 failures; catch-sim 189 (was 186), 0 failures; check.py 268 (was 238), 0 failures in five full runs. Service worker cache rlx-v10.

Deferred: X15 (PLAN text for the new values), X16 (effects still outside the standard: the ball trail, a pop particle's highlight bit, the splash's white top), X17 (device pass).

## 2026-11-25: plan update 2: new hard rules (full screen, no points, no saved state, back gesture), rows U1, B2, S1, X1

Models that ran: written in the design chat on Fable; applied to the repo in a docs-only session by Sonnet 5.5 (claude-sonnet-5-5), no agents. No code changed.

Changed: docs/PLAN.md merged, not replaced. Sections 2 (hard rules), 2a (evidence) and 2b (wind-down rules) replaced by the update's; section 6a (row B2) replaced by the update's Bricks fix; new sections 6c U1 Putt, 6d S1 Stack, 6e X1 Strip-down added after 6b; section 8 Parked is now P3 only. Sections 3, 4, 5, 6 and 6b are kept as they were, each with one line under its heading saying it is superseded in part by the hard rules of update 2 and that row X1 brings the build in line. docs/style-reference-putt.jpg added. BACKLOG: Queue is U1, S1, X1, then B3; P2 Stack removed from Parked (now S1); P3 kept.

B2 was already Done (the wind-down build, 2026-11-25), so it was not re-queued and C1 was left as it is. The update's B2 adds the thumb-travel fraction (50 percent of the screen width moves the paddle end to end, one shared config value) which is not built: it needs its own small row.

## 2026-11-25: U1 Putt

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5); builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by a second Opus 5.5 agent (claude-opus-5-5).

Built: games/putt/ (index.html, putt.js, sim.js, gen.js; sim.js and gen.js have no DOM) per PLAN §6c: pull-back-and-release shot with a dotted guide and power bar, 120 Hz swept physics (220 px/s top speed, 55 px/s^2, 85 percent bounce, sand, water back to the shot's origin, hole capture under 140 px/s), a seeded level generator with a solver on the same sim.js and a fallback after 30 rejects, levels built in a worker ahead of play, the dusk draw of level 1 only from minute 10, haptics 10, 6 and 24 ms, no text, no storage, edge touches under 24 CSS px ignored. PUTT tile on the hub (tiles step down to 15 px at logical height 240). sw.js adds games/putt/ and its four files, cache rlx-v11. README updated. Tests: tests/putt-sim.mjs (new, 69 checks, 200 levels per difficulty on five heights, 3000 random shots with no tunnelling), tests/check.py 305 (was 268), bricks-sim 230 and catch-sim 189 unchanged; all pass. shared/, Bricks and Catch unchanged.

Plan conflict: PLAN §6c's Gesture section said closing the app saves and reopening resumes; the hard rules and "No saved state" say nothing is stored. Putt stores nothing, and the sentence was struck from §6c.

Review findings and fixes (no blockers; verdict fix, minor):
1. should-fix, Putt play time never reaches the shared clock, so reopening restarts the ramp. Not changed: Pedro said a later row removes the clock. No row.
2. should-fix, the first opening drew an empty sea until the worker returned (a level-3 draw takes about 170 to 500 ms on desktop). Level 1 and 2 draws are now built on the page at the first frame; a level-3 request goes out at module load. Equal odds kept. New browser check: a level-1 or 2 opening has its course in the first frame (fails without the fix); a level-3 opening lands within 3 s. Fixed in part: a level-3 opening still shows the sea alone until the worker lands (262 ms headless); phone check in X19.
3. nit, the fallback ignored its seed. Hole x, block size and place now follow the seed; 40 seeds give 40 different courses (was 1), 171 fallbacks solved within 1 to 2 strokes and keep the placement rules. Fixed.
4. nit, diagonals could be 19.80 px. The leg is now 15 to 35 px, so 21.2 to 49.5 px; test tolerance tightened to 1e-6. Fixed.
5. nit, the 24 ms sink tick could be swallowed by the 40 ms gap after a bounce near the hole. A bounce within 8 steps before the drop no longer ticks, and a sink tick that still lands in the gap goes out when it ends. 178 test shots lose the sink tick with the old rule and none with the new one. Fixed.
6. nit, up to 20 s after the last touch counts as active play. The fix agent's edit was refused by the permission system; not made. X18.
Judged acceptable by the reviewer: no drawScene (sea full height, no sun or stars; matches the reference), Putt's own buzz() in place of shared tick(), the smaller hub tiles.

Not verifiable headless: no wait on the first opening and between holes on the phone, the three ticks by feel, Chrome's vibrate gate, the back gesture, touch feel, fps, reduced motion in a browser.

Deferred: X18 (idle window), X19 (device pass), X20 (PLAN amendments for the choices made where it is silent), X21 (rule number in §6c).

## 2026-11-26: S1 Stack

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5); builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by the builder agent, Opus 5.5.

Built: games/stack/ (index.html, stack.js, sim.js; sim.js has no DOM and no imports) per PLAN §6d: tap anywhere drops the sliding block, overhang breaks into pixel bits, near-perfect drop within 2 px snaps and regains 2 px up to 60, a complete miss plops and the same block returns, a floor under 12 px is followed by a fresh 60 px block, the camera slides the tower down one floor per drop past mid-screen, pace 40 to 80 from 50 with the dusk ceiling falling 80 to 40 over minutes 10 to 12, haptics 8 ms landed and 16 ms near-perfect with the shared 40 ms gap. No HUD, no text, nothing stored; touches within 24 CSS px of an edge are ignored. Shared clock, scene and tokens reused and unchanged (git diff shared/ empty). Hub STACK tile is active; service worker rlx-v12. Tests: tests/stack-sim.mjs (109 checks, 15 simulated minutes), Stack checks in tests/check.py (354 in all), bricks-sim 230, catch-sim 189, putt-sim 69, all passing.

Review findings and fixes (no blockers):
1. should-fix, a block already sliding never followed the dusk ceiling down, so an idle player was still at 80 at minute 13. The sliding block's speed and the pace are now clamped to the ceiling every step; a test covers an untapped block through minutes 10 to 13. Fixed.
2. should-fix, a taller screen after the tower had been trimmed left the tower floating above the horizon. Resize now also lowers the tower until its lowest kept floor reaches the horizon; four resize round trips are tested. Fixed.
3. nit, a second finger dropped an unaimed block. Non-primary pointers are ignored; real two-touch check added. Fixed.
4. nit, after a clock reset a sliding block keeps its old speed until the next drop. Kept, as in Bricks X8(c); proposed in X22.
5. nit, the horizon was a literal H - 42. Now SEA_HEIGHT from shared/pixel.js. Fixed.
6. nit, Stack's time is in memory only and is lost on return to the hub, as in Putt. Left to X1.

Not verifiable headless: tap-to-drop latency and feel, the 8 and 16 ms ticks told apart by feel, Chrome's vibrate gate, fps, the camera slide, the back gesture, the look at dusk and outdoors, reduced motion on a device, split screen and rotation.

Deferred: X22 (PLAN amendments), X23 (device pass).

## 2026-11-26: X1 strip-down

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build; fixes applied by the main chat, Sonnet 5.5.

Built: PLAN §6e across the hub, Bricks, Catch, Putt and Stack. No HUD anywhere (no back control, score, count, rally or run, no font import in any game; the Bricks pause-ring chevrons are pixel masks). All saving, restoring and stored counts removed; shared/settings.js and shared/store.js deleted; haptics always on; stored rlx.* keys cleared on every start. Manifest display fullscreen. Shared INPUT {thumbTravel 0.5, edgeIgnoreCssPx 24}, atSideEdge() and thumbSensitivity() in shared/pixel.js; Catch's boat now moves end to end over 50 percent of the screen width; every game ignores touches beginning within 24 CSS px of a side edge. Hub: four active tiles, nothing else. Architecture (not in PLAN, proposed X24): the hub opens each game in a fullscreen iframe with one history entry, so the in-memory session clock survives across games and the back gesture is the only way home. README, PLAN §4, §5, §6 and §6b brought in line. Tests: bricks-sim 215, catch-sim 181, putt-sim 70, stack-sim 109 (the edge key checks removed), tests/check.py with new checks (storage empty after play, no text or button on any game, hub tiles only, fullscreen manifest, edge touches, back gesture, one clock across games, the 5-minute reset, the real-vibrate activation check). Service worker rlx-v14.

Review findings and fixes:
1. should-fix, Stack ran inside the not-yet-shown frame and advanced the session clock while the tile was held: Stack counts play only once its frame is shown. Fixed.
2. should-fix (process), the frame architecture is the builder's choice, not PLAN's: kept, proposed as X24 for Pedro's veto.
3. should-fix (process), PLAN §4 and §6b were edited beyond "sections 5 and 6", and the old Proposed row X1 clashed with the Queue row: the §4 edit closes that Proposed row (removed); stale rows marked in X19 and X29.
4. note, Bricks still drags at 1.2 and PLAN §6 now says so: proposed as X26.
5. nit, Putt and Stack kept their own 24 px edge code: both use atSideEdge from shared/pixel.js now, their CONFIG key and its test check removed. Fixed.
6. note, a game opened by its direct URL has no way back: proposed as X31.
7. note, one inert back after a reload on a game entry: the hub steps back one entry instead of replacing it. Fixed; reasoned from code, not run on a device (X25).
8. nit, dead code: not changed. drawTextOutlined is in use (drawFitted calls it for the hub); COLORS.card is read by tests/check.py as a fallback; .sr-only predates X1. Left.
9. note, the first launch after deploy mixes an old hub with new games for one session: harmless.

Not verifiable headless: one edge swipe in the installed fullscreen app (if Android needs two, switch the manifest to standalone), vibrate in the frame on real Chrome for Android, display-cutout insets, a real kill and relaunch, feel and fps. Proposed as X25.

Deferred: X18 (Putt idleS), X21 (§6c rule number), X24 to X31.

## 2026-11-26: B3 thumb travel, and the Proposed rows cleared

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5), which did the build itself; reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build. No separate builder agent was used. Fixes applied by the main chat.

Built: Pedro's feel report: Bricks and Catch still need too much thumb amplitude. The shared INPUT.thumbTravel went from 0.5 to 0.35 of the screen width, end to end. Bricks now takes its drag sensitivity from the shared fraction as Catch does (X26); CONFIG.sensitivity is gone (about 2.2 at a 135 px field and a 30 px paddle). Putt's idle window is 10 s (X18). The build choices of X3, X8, X10, X15, X20, X21, X22, X24, X27 and X28 were merged into PLAN (§2b, §3, §5, §6, §6b, §6c, §6d, §6e), with the parts X1 made void left out. sw.js cache rlx-v15. Tests: bricks-sim and catch-sim thumb checks at 35 percent, a Bricks browser check of the sensitivity, putt-sim checks idleS.

Review findings and fixes: PLAN contrast standard stated as delta E 10 (it is 20); stale "sensitivity" in the §6 config line; Putt slide-in timing (starts 800 ms after the drop); §3 intro on the HUD; loop-breaker wording; a Bricks-only serve rule in the shared section; Chrome's vibrate gate now stated for every game; the pause-ring question kept open as X33 instead of dropped; X32 regained items from the rows it replaced; no Bricks browser check of 35 percent (added). All fixed.

Closed without code: X29, X7, X6, X31, X4 (superseded by X1, or accepted and documented). X2, X12, X17, X19, X23 and X25 became X32 (real-device pass). X16 and X30 stay Proposed.

Not verifiable headless: how 35 percent feels on a phone (it may now be too little; it is one value in shared/pixel.js), and everything in X32.

Deferred: X32, X33, X16, X30.

## 2026-11-26: B3a thumb travel 28 percent, Putt pull cap 48 px

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5), which also reviewed its own diff once. No separate reviewer agent was used.

Built: Pedro's feel report (follow-up to B3): Bricks and Catch still need about 20 percent less thumb travel, and Putt about 20 percent less pull for full power. The shared INPUT.thumbTravel in shared/pixel.js went from 0.35 to 0.28 of the screen width, end to end, still the one value both games read (sensitivity about 2.8 for Bricks, 2.9 for Catch). Putt's CONFIG.pullCapPx went from 60 to 48 logical px. Power is min(pull, cap) / cap in sim.js pullShot, so full power is reached exactly at the cap and the aim still follows the pull vector; the 4 px cancel distance, the power bar (five bars from power), the guide dots (from the shot direction) and the pull ring (at the thumb) have no constant tied to 60, so nothing else changed. PLAN §6a, §6b, §6c and §6e and the README brought in line. sw.js cache rlx-v16. Tests: bricks-sim and catch-sim thumb checks at 28 percent; the Bricks and Catch browser checks at 28 percent; putt-sim checks the 48 px cap, half power at 24 px, full power exactly at 48 px in any direction and not before, and the aim along the pull; the check.py shot planner samples pull lengths at 0.8 of the old ones, so it covers the same powers. bricks-sim 219, catch-sim 181, putt-sim 71, stack-sim 109, tests/check.py 0 failures.

Not verifiable headless: feel on the phone; both are one value each.

Left as is: the X32 Queue row still says "thumb travel at 35 percent (B3)"; this session was told not to touch other rows.

## 2026-11-26: H2 hub redesign, the card grid

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5). No separate reviewer agent ran in the build; the main chat runs one.

Built: Pedro chose option 1 of four hub mockups (the grid). The hub is now a 2x2 grid of four big framed cards over the sunset scene, each a small window onto its game in the game's own scene colours: Bricks (three columns of bricks, the ball and its trail, the paddle), Catch (boat, sun, sea, a shell, a starfish, a pearl, a leaping fish; the sprites are the game's own masks from games/catch/sim.js), Putt (hole and flag, the ball with its dotted aim guide, a coral bar, a peg, water, a sand trap, a salmon block on tall cards), Stack (a tower of four to eight floors, the next block above, the sea at the base). Coral frame with the 1 px edge all round and stepped corners; every colour a token or a PLAN §3 mix. The windows step toward dusk with the hub's scene; the pieces keep their colours. No wordmark, no labels, no text: the hub no longer imports shared/font.js. font.js is kept: no page loads it, but tools/make-icons.py reads it to draw the app icons. Layout (PLAN §5a): side margins clear of the 24 CSS px side band and the safe insets, 5 px gaps, the grid ending 28 px above the horizon so the whole sun shows, the cards as tall as fit up to twice their width (about 56 x 80 at logical height 240, 56 x 110 at 300). Behaviour as before (frame on pointerdown, shown on pointerup, one history entry, back returns, a slide off a card opens nothing, the hub's clock shared); a touch that begins in the 24 CSS px side band now opens nothing on the hub too (the old tiles sat clear of the band, so nothing reachable changed). New file hub/cards.js (layout, parts, drawing; no DOM), added to sw.js FILES; sw.js cache rlx-v17. PLAN §2 (hard rules: the hub is the four cards; no text anywhere), §2b, §3, §4, §5 and the new §5a; README; tests/contrast.mjs comment; X32 in BACKLOG (thumb travel 28 percent (B3a) and Putt's 48 px pull cap; the grid hub's card size and tap comfort in place of the PUTT tile at 15 px; card frames in place of tile labels).

Tests: tests/check.py hub checks rewritten for the cards (the tile, label and wordmark checks encoded the old design and are replaced, none loosened): four equal cards in a 2x2 grid in game order, equal gaps, at least 40 logical px each way, centred, inside the safe area and clear of the side band, the sun and sea below, as big as fit; no text drawn (fillText and strokeText counted in every page and frame) and no font loaded; each card opening its own game. New run_hub_grid: logical heights 240, 300 and 400 at 360 and 412 CSS px, device scale 2.625 and 3, with and without safe-area insets (24 runs): layout, crisp, each card opening its game, side-band touches opening nothing, every piece inside its window and none overlapping. Contrast (B4 method): each card frame against the scene and every piece against the window colours behind it at sunset and all 10 steps on six views, and the colours drawn in each window checked against its parts at sunset, step 5 and dusk. The ball trail in the Bricks card stays outside the standard as in the game (delta E 16.42, PLAN §3, X16). bricks-sim 219, catch-sim 181, putt-sim 71, stack-sim 109, tests/check.py 925 checks passed, 0 failures.

Not verifiable headless: how the cards look and feel on the phone (part of X32).

## 2026-11-26: X33, X30, X16, X32 closed; H2 review fixes and the low card grid

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5). No separate reviewer agent ran in this session; the main chat runs one.

Pedro played the build on his phone (2026-11-26): the games are great, thumb travel and ball travel are right now, the pause marker is not needed; close all open rows.

X33: the pause markers are gone: the ring with chevrons in Bricks and the ring with a square in Catch (drawRing, chevron, RING_R, CHEVRON_L/R, RING_FILL and the ring's layout point removed). Putt and Stack drew no pause marker (Putt's pull ring is the shot gesture, not a pause sign). Pausing is unchanged: first opening paused, the touch that resumes, the 250 ms resume, the hidden and pagehide pause, Catch's 400 ms grace, the session clock rules. PLAN §2, §3, §6 and §6b now say no pause marker. Tests: the pause-ring rows of the B4 contrast checks in bricks-sim and catch-sim and the ring pixel check in check.py were removed with the ring (no other check loosened); new checks: bricks.js and catch.js have no ring or chevron code and their draw() does not read the pause mode; in the browser the sea in a paused frame equals the bare scene from shared/pixel.js drawScene pixel for pixel (Bricks on opening and after a lift, Catch on opening, both opened from the hub at sunset, step 5 and step 10). Against the old code these checks fail (301 and 116 pixels differ).

X30: the Putt check "ticks: release 10 ms ..." passed in every run: 7 full runs of tests/check.py and 20 runs of the Putt browser test alone, 27 in all, each on a fresh random level, 0 failures. Not reproduced; closed.

X16: accepted as built. PLAN §3 states the ball trail, a pop particle's highlight bit and the splash's white top are outside the B4 standard (accepted, 2026-11-26). No code change.

X32: closed on Pedro's report. His report covered how the games feel, thumb travel and ball travel, and the pause marker. It did not cover, so this session does not confirm (list completed by the review of 7df2da1): tick strengths told apart, vibrate on a game opened from its card, the look at low brightness (edges, ink, keel too heavy or not), reduced motion, kill and reopen opening the hub, the first back after a reload, the hub's card size and tap comfort, Putt's first opening and the wait between holes, Stack's tap latency and camera slide, installed-app fullscreen and offline, one edge swipe back to the hub, outdoors brightness, fps, safe-area insets with a display cutout, split screen and rotation. They are row X34 (Proposed), PLAN §8.

H2 review fixes, with Pedro's answer on the hub layout (it replaces the "grid 28 px above the horizon" rule of the first fix list):
- The cards sit low, in the thumb's reach: the grid's bottom is max(8 px, 5 percent of the height) above the bottom safe inset. Cards at most 1.3 x as tall as wide (GRID.maxRatio; the approved mockup is about 1.25): 56 x 72 at 360 CSS px, 57 x 74 or 58 x 75 at 412, at logical heights 240, 300 and 400 (the H2 build drew 56 x 110 from y 5).
- The hub's horizon moved up to 8 px above the grid: the cards sit on the sea, which runs behind and below them; the sky above is the picture: the sun on the horizon with a radius of 0.3 of the sky (24 to 40 px), three clouds clear of the sun, the dusk stars above the sun. drawScene (shared/pixel.js) takes optional seaHeight, sunRadius and glintDepth; the games use the defaults and draw exactly as before (the sea split is now one function, 13/14/15 at 42 rows). hub/cards.js hubScene holds the hub's options.
- On the sea the coral frame's old edge failed the B4 standard (contrast 1.51 on the dusk sea), so the card's outer 1 px edge is now the keel colour, as Catch's hull below the horizon; the window keeps its coral edge. Worst frame pair now passes; the weakest hub pair is the Bricks card ball on sky band 7 at dusk, 3.16.
- Stack card: floor 0's bottom on the window's horizon, as games/stack/sim.js floorTop (it sank 2 px).
- PLAN: §6c's "smallest tile 15 px" line marked superseded by H2; §6b's "use the shared pixel font" now says the reference's lettering does not apply; §5a rewritten (layout rule, sizes, Bricks card bricks 13 px wide (14 at 58 px), a departure from 15; sw.js still precaches shared/font.js though no page loads it; acceptance list).
- tests/check.py hub checks: grid bottom at its margin exactly, 5 px gaps exactly, the card width from the margins, the height 1.3 x the width, the horizon exactly 8 px above the grid with at least 40 px of sky, stated card sizes per view at heights 240, 300 and 400, the whole sun at its radius on the horizon and clear of the cards, sea behind and below; card frame contrast read from the hub's own scene under and round each card at all 11 steps; frame pixels keel / coral / coral edge. Screenshots at 360x800 and 412x915 at sunset and dusk looked at; the 360x800 one copied to the mockups folder as hub-built-360x800-v2.png.

sw.js cache rlx-v18 (no file added or removed). README updated. Tests: bricks-sim 219, catch-sim 181, putt-sim 71, stack-sim 109, 0 failures; tests/check.py 1024 checks, 0 failures.

Not verifiable headless: how the low grid and the keel frame edge look and feel on the phone.

## 2026-11-26: review fixes for 7df2da1 (hub sun, sky, sea glints; X32 honesty; X34)

Models that ran: main chat Sonnet 5.5; reviewer Opus 5.5 (fresh agent, read-only, on 7df2da1); fixes applied by the P3 builder, Opus 5.5 (claude-opus-5-5).

Review findings and fixes:
- [should-fix] The hub's sun ran to the right edge at radius 40 (x 96, disc 56..135 on a 135 px canvas). hub/cards.js hubScene now puts it at x = min(96, 135 - radius - 4) (GRID.sunEdge 4): at logical height 300 it is x 93, radius 38. tests/check.py reads the sun's x from the hub and checks the whole disc, both side pixels on the horizon row and the 4 px margin on every tested view.
- [should-fix] New Proposed row X34: device check of the low grid hub and of what Pedro's report did not cover. PLAN §5a Accept points at X34, not the closed X32.
- [should-fix] X32's closure now lists everything the report did not confirm (BACKLOG Done, this log's X32 paragraph, PLAN §8). P3 moved from Parked to the Queue (Pedro's decision of 2026-11-26), so §8 parks nothing.
- [nit] PLAN §5a: the card-size sentence is qualified with the tested insets (32 CSS px top, 16 bottom).
- [nit] Hub sky and sea: a fourth cloud over logical height 300 (x 58, 0.24 of the sky, clear of the sun); hub-only sea glints in the side margins and under the grid (hub/cards.js seaGlints), each 2 px clear of every card. drawScene takes them as a new optional list; the games pass none and draw as before (their pixel checks against drawScene pass). Checks: cloud count by height; glints on the sea, 2 px clear of every card, drawn in the glint colour.
- [nit] PLAN §6b, §6c, §6d and §6e: the hub-tile lines are marked superseded by H2.
- Left as is, by the reviewer's note: the keel card edge (Pedro's question, X34).

Also: tests/check.py takes --only a,b to run named parts while working (the full run is the check).

sw.js cache bumped (hub/cards.js, shared/pixel.js and index.html changed). Test results are in the P3 entry below, which ran the full suite after both changes.

Not verifiable headless: how the moved sun, the fourth cloud and the sea glints look on the phone (X34).

## 2026-11-26: P3 Android app for Google Play (build)

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5). No separate reviewer agent ran in the build; the main chat runs one. P3 stays in the Queue until that review and Pedro's device check.

Built (PLAN §6f):
- android-app/: Capacitor 8.6.3 (latest stable), package io.github.apcanario.rlx, name rlx, minSdk 24, compileSdk and targetSdk 36. The web files are bundled (tools/build-www.mjs copies exactly sw.js FILES into android-app/www; cap sync puts them in the APK) and served from https://localhost/ with html5mode off. Merged manifest: VIBRATE the only user permission (INTERNET removed; the APK also carries androidx's own signature permission DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION, not a user permission), no cleartext, no backup, no FileProvider, one portrait activity.
- Native haptics: RlxHapticsPlugin (Java), vibrate({ ms }) as VibrationEffect.createOneShot at the default amplitude. shared/native.js finds the plugin (the hub's first, the page's own second); shared/haptics.js send() uses it, else navigator.vibrate as before; tick() keeps the 40 ms limit; Putt and Stack's buzz() send through it. No game calls navigator.vibrate itself any more.
- MainActivity: splash on the flat sky-top colour with no icon, immersive (bars hidden, transient on swipe, re-applied on resume and focus), content into the cutout (shortEdges; Capacitor SystemBars in css mode carries the insets), back goes back in the WebView inside a game and falls through to Android at the hub. Debug builds log each back decision (tag RLX).
- Paths: the hub's cards now open games/<game>/index.html: Capacitor's local server answers a folder URL with the app's index.html, so a folder URL would have nested the hub in the frame. The service worker is not shipped in the app and pixel.js does not register it there.
- Icons: Pedro's approved beach-sunset set: launcher mipmaps (legacy, round, adaptive with monochrome) in the Android res; ic-play-512.png and the feature graphic in docs/play/. tools/make-icons.py now draws the web icons from tools/rlx_art.py (the same art, no lettering); icons/icon-512.png equals the Play icon. Web manifest name and hub title now rlx.
- CI: .github/workflows/android.yml: Node tests, web copy, cap sync, JDK 21, the runner's Android SDK (platform 36), debug APK as artifact rlx-debug-apk, an APK check (package, label, minSdk 24, targetSdk 36, permissions, web files equal to sw.js FILES), and with the four RLX_* secrets a signed release .aab (artifact rlx-release-aab; versionCode is the run number). The emulator smoke job runs on manual runs only; its one full run passed: hub drawn, Stack and Bricks opened from their cards, one back each to the hub, back at the hub left the app, the app's vibrations in the vibrator log, no page errors, no network errors, no crash.
- Docs: docs/PLAY.md (debug APK install, the upload key keytool command, the four secrets, Play Console steps, the optional emulator check, a local build), docs/play/ listing.md (short description 76 characters), data-safety.md, content-rating.md, privacy-policy.html (also at the repo root for Pages, /4rk4d3/privacy-policy.html; identical copies, checked; not in the app or sw.js FILES), five screenshots 1080 x 2400 (hub, Bricks, Catch, Putt, Stack mid-play, made by tools/play-screenshots.py from the real pages; looked at).
- PLAN §2 (Android line, the shell's packages), §4, §6f (new), §8; BACKLOG: P3 in the Queue, X35 proposed (remove shared/font.js, which nothing reads now). README.

Tests (full run after all changes): tests/check.py 1126 checks, 0 failures; bricks-sim 219, catch-sim 181, putt-sim 71, stack-sim 109, haptics-native 19, 0 failures. New tests/haptics-native.mjs (19 checks: the plugin on the hub, in a game frame, with an unreadable top window, rejecting and throwing plugins, no plugin, the 40 ms limit and tick lengths on the native path, navigator.vibrate unchanged on the web, no game calling navigator.vibrate, the service worker not registered in the app). putt-sim and stack-sim: their one-vibrate-site check now asks for one send() through shared/haptics.js and no navigator.vibrate (same strength). tests/check.py: card src games/<game>/index.html (both card-opening checks); the version-bump check follows the hub title rlx; static Android checks (config, SDK levels, permissions, cleartext, portrait, the plugin and back code, the icons, the web copy equal to sw.js FILES byte for byte, no keystore or secret in git, .gitignore, the workflow, the store docs and screenshots); the icon-equals-Play-icon check replaces the font-has-RLX check. sw.js cache rlx-v20 (shared/native.js added).

Not verifiable headless: installing and playing the APK on a phone (immersive bars, the cutout, back, haptics feel, offline, fps, brightness); everything in X34.

Only Pedro can do: create the Play developer account; make the upload key and add the four secrets (docs/PLAY.md); fill CONTACT_EMAIL in the privacy policy and listing; install the debug APK and play it; create the app in the Play Console, fill listing, Data safety, content rating, privacy URL; run the closed test; apply for production.

## 2026-11-26: P3 review fixes

Models that ran: main chat Sonnet 5.5; reviewer Opus 5.5 (claude-opus-5-5), fresh, which had not seen the build, found these; fixes applied in this chat by a builder agent, Opus 5.5 (claude-opus-5-5).

Review findings and fixes:
1. blocker, Play refuses screenshots whose long side is more than twice the short side; ours were 1080 x 2400 (2.22:1): tools/play-screenshots.py now renders at 360 x 640 CSS px, scale 3, 1080 x 1920 (9:16), touch points moved into the shorter screen; the five screenshots remade and looked at (hub grid, Bricks, Catch, Putt mid-aim, Stack). tests/check.py asks for 2 to 8 screenshots, 1080 x 1920 RGB, long side at most twice the short; listing.md, PLAN §6f Accept and README say so.
2. should-fix, PLAY.md §4 step 5 now states the closed-test rule (personal accounts created after 13 Nov 2023: at least 12 testers opted in continuously for 14 days before applying for production; organisation accounts exempt; per app; testers install through the Play opt-in link); step 1 notes the possible physical-device check in the Play Console app.
3. should-fix, listing.md claimed "Lift your thumb and the game waits" (Stack keeps sliding, Putt's ball rolls): now "Put it down whenever you like". The rest of the listing checked against PLAN §2, §6 to §6f; "nothing stored" made "no game or personal data stored" (item 9).
4. should-fix, content-rating.md Violence: No (cartoon, abstract pixel creatures, no injury, blood or conflict), the "falling object" reasoning dropped; if the questionnaire's examples include cartoon animals in unrealistic conflict, Yes, mild cartoon or fantasy violence, not against humans, no blood: at worst PEGI 7 / ESRB Everyone.
5. should-fix, data-safety.md: the Advertising ID declaration (apps targeting API 33+): No.
6. should-fix, android.yml: `jarsigner -verify` passed an unsigned bundle. Now `-verify -strict` against the upload keystore and alias (plain -strict fails a self-signed upload key with "certificate chain is invalid", tried locally), and the output must contain "jar verified" (an unsigned jar exits 0 with "jar is unsigned"; tried locally; a bundle signed by another key fails).
7. should-fix, versionCode was the bare run number, which resets if android.yml is renamed or recreated: app/build.gradle adds 100 (one line; static check added); PLAY.md §4 and PLAN §6f say why and that Play refuses a lower versionCode.
8. should-fix, PLAY.md §3 secrets wording made accurate: push to main and manual runs, a manual run can start on any branch by anyone with write access; low risk with a single owner; optional GitHub Environment limited to main.
9. should-fix, privacy policy (both copies, still identical): "no game data or personal data is stored"; the framework and WebView keep their own technical files. data-safety.md says the same; the answer stays No.
10. nit, PLAY.md §1: artifact download needs a GitHub sign-in, comes as a zip, expires (90 days by default).
- Proposed X36: pin actions by SHA, validate the Gradle wrapper, an API 36 smoke run for predictive back.

Tests: tests/check.py 1127 checks, 0 failures; bricks-sim 219, catch-sim 181, putt-sim 71, stack-sim 109, haptics-native 19, 0 failures.

No shipped web file changed (docs, screenshots, the privacy policy, build.gradle and the workflow are not in sw.js FILES), so the sw.js cache is unchanged.

P3 stays in the Queue until Pedro's device check (PLAN §6f).

## 2026-11-26: Case study notes, the conversation's key exchanges

Written for Pedro's portfolio case study (docs/ rows are the record of what was built; this entry is the record of how the decisions were made). Times are Lisbon. The main chat ran Sonnet 5.5 (thin, orchestration); builders and reviewers were fresh Opus 5.5 agents. Pedro's words are quoted from the chat.

1. **A row that could not be built, and the stop (02:01).** The prompt was "build the first Queue row as written": B3, a real-device pass of Bricks plus tuning from Pedro's feel report. There was no report and a headless session cannot play on a phone. The chat stopped and asked for the one missing input instead of guessing tuning values. Pedro's answer was one line: "Bricks still needs too much thumb amplitude."
2. **Feel reports, one sentence each, tuned one shared value.** Thumb travel went 65 percent of the screen width (first build) to 50 (PLAN) to 35 ("Same for catch") to 28 ("still needs to be smaller by about 20%"). The lesson built into the code: sensitivity is derived from one named shared fraction, never a per-game multiplier, so "Bricks and Catch need to be the same" was a one-value change. Putt got the same treatment on pull ("not so much pulling to reach full power"): the pull cap went 60 to 48 px, power rising in proportion to the pull and full exactly at the cap.
3. **"Clear them all" (02:04).** Ten builder-made choices sat in the Proposed list. PLAN §7 says Pedro vetoes instead of confirming, so on "carry out the rest" they were merged into PLAN with the parts the strip-down had made void left out. A fresh reviewer then found a wrong claim the builder had written (the contrast standard was stated as delta E 10, the tests enforce 20) plus a stale config line and a timing error. This is the builder/reviewer split paying for itself: the author of a document does not check it.
4. **"The homepage is boring" (08:49).** An agent was sent to design four hub options as JPG mockups with no app name: a grid of cards, the scene itself as the menu, full-width bands, round portholes. Pedro picked the grid. The builder then filled the screen height, and a fresh reviewer flagged that the top row ended up at the top of the screen, out of one-thumb reach. Pedro's decision: "cards at thumb reach, illustration on the sky above or something, just a sunset gradient maybe." That became the low grid on the sea with the sunset sky above. A contrast test failed on the dusk sea (card frame at 1.51), so each card's outer edge became the keel colour (3.16): a design change driven by a measurement, not taste.
5. **"There's no pause button which now isn't needed" (09:22).** The pause rings in Bricks and Catch had been an open question since the strip-down (a HUD in a game with no HUD). Pedro's answer removed them; pausing itself did not change, and a new browser check compares a paused frame pixel for pixel with the bare scene (it fails on the old code).
6. **"Close them all."** Four open rows were closed on Pedro's report. The records say plainly what the report did not confirm (installed fullscreen, offline, edge-swipe back, outdoor brightness, fps, cutout, rotation) and carry those into the next device check, instead of claiming them tested.
7. **Going to Google Play (09:35).** Pedro: "I need something that gets approved on Google Play" and asked for an icon "from a beach sunset", app name "rlx". Research before the plan: new apps must target Android 16 (API 36); personal accounts created after 13 Nov 2023 need a closed test with 12 testers for 14 days, per app; and a bare website wrapper risks rejection. Decision: a Capacitor app with the game files bundled, plus a small native haptics plugin, not a live-site wrapper, so it works offline and the native vibration is not gated by Chrome's tap rule. Pedro has no developer account yet; the question of one account for several apps (Groovebox, RSTR to come) was answered (one account, but the closed test repeats per app) and parked with "let's think about that once the apk is ready."
8. **Building a release pipeline blind, and the cost (10:37 to 10:58).** The cloud workspace cannot build Android, so GitHub Actions was the build. It failed four times in a row, each a step further: a YAML colon, the SDK licence step, how aapt2 prints the minimum SDK, two Capacitor stub files in the APK. The agent then added an emulator smoke test that nobody asked for and kept iterating on it. Pedro: "Keeps failing", then "Yours to own and mine to pay in token usage", then "Just do it right." Outcome: the smoke job was cut to manual-only, polling stopped, the full process (green build, fresh reviewer, fixes applied in the same chat) ran once. The honest lesson for the case study: an unattended agent loop on CI needs a scope fence and a stop rule, and the person paying for it should not have to ask twice.
9. **The reviewer's blocker (11:20).** The Play screenshots had been rendered at 1080 by 2400, a 2.22:1 ratio, and Play refuses screenshots whose long side is more than twice the short side. They were re-rendered at 1080 by 1920. The same review caught a listing claim the games do not back ("lift your thumb and the game waits": false for Stack and Putt), a signed-bundle check that would have passed an unsigned file, and a content-rating answer justified with spin instead of facts (a fish eats a sea urchin: cartoon, abstract).
10. **The first real test (11:21).** Pedro installed the debug APK from the CI artifact: "Works so good!!! It's perfect." What that confirms: it installs, runs and plays well on his phone. Not confirmed: vibration strength (and whether the system's touch-feedback switch silences it), outdoor brightness, cutout and rotation.

Process notes worth keeping: Pedro never approves proposals, he vetoes, and short decisive sentences ("close them all", "just do it right") were enough to steer large pieces of work; every unit got a reviewer that had not seen the build; tuning rows (one constant each) skipped the reviewer; a row is only closed with an honest list of what was not checked; and the one thing the process cannot do is play the game on the phone, which is why "feel report" is the input the whole tuning loop waited for.

## 2026-11-26: X37 social teaser assets

Added: docs/social/rlx-story-1080x1920.png (Instagram story), docs/social/rlx-post-1080x1440.png (3:4 post), docs/social/caption-teaser.md, tools/social-teaser-story.py and tools/social-teaser-post.py (they regenerate both images, byte for byte, from tools/rlx_art.py and shared/font.js).

Design, from Pedro's feedback in order: no system fonts, everything on the pixel grid; text "rlx", "games for no brain power", "coming soon"; "coming soon" lower case in the same ink as the rest, in the water, no box ("it's not shouting, it's whispering"); the games shown as a composition, not scattered pieces: bricks as clouds with a blue ball and trail knocking one out (Bricks), a piece falling toward the sailboat (Catch), a ball with a trail rolling to the hole (Putt); the stack tower dropped. The beach is raised so the Putt scene clears Instagram's reply bar.

Pedro confirmed the caption's "free, no ads" and "nothing to win or lose" as true. No app file changed; sw.js cache unchanged. Models: main chat Sonnet 5.5, no agents.

## 2026-11-26: X38 the web app updates itself

Pedro: the Pages version was older than the app. The live site was current (sw.js rlx-v20, checked with a cache-busting URL); the cause is the cache-first service worker: a new version installed on one visit and showed on the next, so the first open after a deploy always showed the old build. Changed: shared/pixel.js reloads the page once when a new worker takes over a page that an old worker controlled (no reload on a first visit, none in the Android app, which does not register the worker). tests/check.py: the version-bump check now expects the open page to load the new deploy by itself, then once more on the next load; its cache poll tolerates the reload. sw.js cache bumped to rlx-v21.

Tests: Node sims 219, 181, 71, 109 and 19 checks, 0 failures; the full browser suite passed, apart from one Stack check once (X39, proposed): "a landed drop ... as N bits" failed in the full run and in 1 of 3 isolated Stack runs with the change, in 0 of 13 without it. 8 more runs with the change: 0 failures. Not shown to be unrelated; the change touches only service worker registration. One effect to know: when a new version deploys, a game open at that moment restarts once (no state is saved).

Not checked: the real phone. If an installed copy on a phone still shows the old build after this deploys, it has to be opened twice once (the old worker does not have this code); after that it updates by itself. Models: main chat Sonnet 5.5, no agents.

## 2026-11-26: plan update 3 (docs only)

Models that ran: design chat and upload, both Fable 5.2 (claude-fable-5-2), in one chat on Pedro's instruction ("do that upload from here"). No builder, no reviewer, no code changed.

Added to PLAN: theme hard rules in §2 (theme follows the phone, every colour a token with a light and a dark value, contrast in both themes); the dark look and starting values in §3; rows D1 dark theme (§6g), U2 open Putt with sand and sea levels (§6h), A1 Glide (§6i). Superseded-in-part lines under §5a (the 2x2 grid) and §6c (Putt's frame). Style references: docs/style-reference-glide.jpg (light and dark), docs/style-reference-putt-open.jpg (sand and sea).

Adapted from the design chat's draft to the repo: the contrast rule points at the §3 B4 standard; dark values are given for the tokens as they are in shared/tokens.js after B4 (blue #436495, brick row 7 #FFA2CE), with dark DUSK ends added; the shell paragraph of D1 names the Capacitor app; Putt keeps the built tee, top-fifth hole, 45 degree diagonals and the 30-reject fallback; Glide pauses on thumb lift as Bricks does (the draft let play go on, which would hand the crab free goals).

Not verified: nothing here was built or tested. The dark hex values are starting points and have not been through tests/contrast.mjs. The mockups are design pictures, not on the 135 px grid.

Queue after this update: D1, U2, A1. The Proposed rows (X39, X34, X35, X36) are untouched.

## 2026-11-26: D1 dark theme

Models that ran: main chat Sonnet 5.5; builder Opus 5.5; reviewer Opus 5.5, which had not seen the build; findings applied by a fresh Opus 5.5 agent.

Built: PLAN §6g. Frozen LIGHT and DARK token sets in shared/tokens.js (mirrored in theme.css), one active-set function read from prefers-color-scheme and its change event, scenePalette mixing inside it; night scene (crescent moon, stars from step 0, navy sea with a moon path) on the same 10-step ramp; hub and the four games dark by tokens only, redrawn within two frames on a switch with no state change; two media-queried theme-color metas and color-scheme on every page, manifest unchanged; Android shell: DayNight theme, values-night launch colour #141026, algorithmic darkening off, uiMode handled by the activity, androidx.webkit dependency. sw.js rlx-v22.

Token values moved from the §3 starting values (contrast check decided): blue #8FB8E8 to #6C8AB1 (0.26 toward #0A0714); cloud #4C3A6E to #463566; keel #0A0714 to #8B898F (black reaches only 2.02 against the night sea). Derived: inkCloud dark #4F2A8F; new tokens white, edgeTarget, line, trapOn; Putt trap mix 0.22 in dark; dark mast and pole line 0.25. sand, wetSand and foam added as tokens, unused until U2 and A1. One test narrowed: in dark Catch's keel is not checked against the pale glint dashes, because a check proves they never lie behind it.

Tests: bricks-sim 242, catch-sim 199, putt-sim 73, stack-sim 112, haptics-native 19, contrast.mjs, tests/check.py 1378 PASS, 0 failures (new: theme, live switch, no colour literal, night ramp, mid-play switch). Light pixel-identical to before in 15 of 15 screenshots.

Review findings and fixes: night ramp had no browser check, fixed (scene-dark); live switch tested only on a fresh opening, fixed (theme-play, mid-play); colour-name blind spot in the literal check, fixed; PLAN figure 2.1 corrected to 2.02. The reviewer's hub star count of 3 was not reproduced: all 4 show at 360x800. Not fixed, Pedro's call: the grey keel, card ring and pale Putt hole (D1b).

Not verifiable here: the Android shell (never built or run), a live mode switch inside the APK, how dark reads on the phone (D1a). Deferred: nothing else.

## 2026-11-26: X35, X36, X39 Proposed rows

Models that ran: main chat Sonnet 5.5; builder Opus 5.5; reviewer Opus 5.5, which had not seen the build. Pedro asked for the Proposed rows to be carried out now.

Built: X35 shared/font.js removed, its 40 glyphs moved unchanged to tools/rlx_font.py because the two social-teaser scripts read them (premise of the row was wrong on that point); sw.js FILES and rlx-v23; font checks kept for the teaser lettering. X36 all 7 actions pinned by SHA, wrapper validation before any Gradle run, the manual smoke job a two-entry matrix (API 35 back key, API 36 back gesture), static checks for the pins, the validation order and the matrix. X39 root cause: the check expected the next block narrower than the dropped one, but a floor under 12 px rightly gets a fresh 60 px block; the check now states PLAN §6d exactly, sim.js untouched, 40 of 40 clean runs after 2 of 40 failing before.

Tests: bricks-sim 242, catch-sim 199, putt-sim 73, stack-sim 112, haptics-native 19, contrast.mjs, tests/check.py 1383 PASS, 0 failures.

Review findings (no blockers) and fixes: tools/rlx_font.py untracked, added to the commit; README tools list missed the font and the social scripts, added. Deferred as Proposed rows: X40 (smoke check does not read the navigation mode), X41 (a rare snap-distance flake in the landed-drop check).

Not verifiable here: the CI workflow as a whole, the API 36 image and gesture run, the wrapper validation step, a distributionSha256Sum in gradle-wrapper.properties (services.gradle.org blocked from here). Deferred: X34, D1a, D1b need Pedro's phone.

## 2026-11-26: U2 Putt, open course and two themes

Models that ran: main chat Sonnet 5.5; builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build, fixed its own finding 1.

Built: Putt per PLAN §6h. No drawn frame; the course is the screen less the safe-area insets and its edges are the walls. Perpendicular stubs, corner cuts and wedges grow from the edges (1 to 2, 2 to 4, 3 to 5 per difficulty); the 14 px gap rule; convex-polygon solids in sim.js with true 45 degree sides. Sand and sea looks alternate from a sand start, drawing only, with light and dark values (new tokens shallow, deep, trapTint, DUSK.sand, DUSK.shallow, puttGround). Generator places barriers first (level 2 shelf, level 3 gates) to keep the stroke ranges; 200 levels per difficulty, no fallbacks. Tests: putt-sim 88, check.py 1411 (new part putt-open), other suites unchanged. sw.js rlx-v24.

Review: edge pieces replacing the old cuts, bars and free diagonals judged a defensible reading of §6h (recorded in §6h build choices; veto freely). Findings: (1) medium, sea sandbanks lost their pale edge on downward slants: fixed in putt.js. (2) medium, level 3 gates all alike: carried as U2a. (3) low, dark sandbanks read as slabs: U2b. (4) low, dark sea ball edge near black: U2b. (5) hub Putt card still framed: U2c. (6) sand trap colour moved by the contrast check: accepted.

Not verifiable headless: the ball bouncing off the glass on all four sides, how both looks read on the phone, cutout and inset placement, level-3 build time on the phone.

## 2026-11-26: A1 Glide, and U2c the open Putt card

Models that ran: main chat Sonnet 5.5 (claude-sonnet-5-5), thin; builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5), which had not seen the build and fixed its own finding 1. After the review the main chat re-ran every Node suite and the full tests/check.py: 0 failures.

Built: PLAN §6i. games/glide/ (index.html, glide.js, sim.js, bot.js): beach air hockey against a crab. The table is the whole screen: a sea strip across the top (round(5 percent), at most 16 px; 12, 15, 16 px at logical heights 240, 300, 400) with the sun's or moon's reflection, an inlet between two buoys as the crab's goal, sand to the bottom edge, a darker sand band along the sides and the bottom wall, the player's goal a gap between two sandcastles above the bottom inset, a dashed centre line and circle, pale starfish and pebbles. sim.js: 120 Hz, swept in sub-steps of at most 0.5 px, puck top speed 220 px/s with drag so a full-speed puck rolls 2.4 table lengths (2.08 measured with the wall losses), 90 percent walls, hits adding the mallet's velocity along the normal (restitution 0.9) clamped to the top speed, the stall push after 2 s under 15 px/s, the pin rule (puck out along the wall, the mallet gives way for 0.25 s), serves at 60 px/s to whoever conceded, the first to the player. bot.js: reaction delay 150 to 300 ms, speed cap, aim error per approach, a silent rubber band of three steps each way, the exit ramp slowing the puck (220 to 150 px/s) and the crab (to 0.6) together. glide.js: relative drag both ways on the shared 28 percent thumb travel, pause on lift, 250 ms resume, first opening paused with the shell on the centre spot, side band ignored, haptics hit 8 to 14 ms by speed, wall 6, goal 24 (always sent), at most one call per 40 ms, a soft pulse and a small wave over the goal mouth, nothing counted or stored, no text, no sound, dark theme live. Hub: five cards in a grid of 2 columns by 3 rows in the thumb's reach (Bricks, Catch / Putt, Stack / Glide), the sixth cell open sea with two glints; where three rows of full-size cards do not fit the sky gives way first, then the cards shrink (logical height 240: no sky, cards 70 tall, 64 with insets); a sky too short for the sun, a cloud or the stars leaves them out. U2c: the Putt card redrawn as the open course on a sand level's colours (no frame, a stub from the edge, a corner cut, pool, trap, peg, block, hole and flag, ball and guide). Tokens: sandWall, courtLine (light and dark, in tokens.js and theme.css), DECOR_AMOUNT 0.2 and DECOR_AMOUNT_DARK 0.3 (set field decorAmount). shared/pixel.js drawScene takes an optional starCount (only the hub passes it; the games draw as before). sw.js lists games/glide/ and its four files, rlx-v25; tools/build-www.mjs copies them (29 files; checked into a scratch folder). PLAN §2, §4, §5a and §6h brought in line; §6i build choices added; README updated.

Choices made where §6i is silent, all listed under PLAN §6i "Choices made in the build": the strip never shallower than the top inset; the inlet 6 px deep with the goal line at its floor; colliders and the 1 px clearance of the mallets; the drag formula; the pin and stall details; the goal pause of 1.1 s; the crab's line, its wind-up and its aim to the side away from the ring; both mallets' hits tick; the look and the new tokens; the masks and colours as data in sim.js; the open sixth cell shows the hub's sea (§6i says "sand or sky"; the hub's cards sit on the sea).

Values moved by the contrast check: the shell's rim is edge(coral), not edge(brick row 7), which reached only WCAG 2.53 on the light court line; the decor amounts came down to 0.2 (light; 0.25 failed against the blue starfish) and 0.3 (dark); the light goal gap moved from the row above the bottom wall line into the band (the ring's bottom row reached it, 1.97). Weakest pairs: light 3.12 (shell on the goal gap), dark 3.31 (ring and crab on a pink starfish); buoys and castles clear the sand by delta E 20 (castles 22.9 at night). Outside the standard, for Pedro's veto (A1c): the shell over the inlet's sea in light, 2.48 at worst, only in the last 6 px before a goal.

Tests: tests/glide-sim.mjs (new, 110 checks: the PLAN values, no DOM, nothing stored, no text or sound, no colour literal, the table at seven sizes, drag, walls, hits, stall, pin in five places, serves, goals, tunnelling from 72 directions and a full-speed sweep, the rubber band and the exit ramp, ten minutes at four sizes with goals at both ends and median rallies of 13 to 31 hits, the hit ticks, B4 contrast in both themes at every step). tests/check.py: hub checks rewritten for five cards in 2 x 3 (one card per game, the open sixth cell, the card size by the rule with the sky giving way, the sun and clouds that fit), the Putt card's pool narrowed to 18 px so it clears the aim guide on the shorter H240 cards, new parts glide (light and dark: opening, pieces as drawn, side band, resume, serve, drag gain both ways, pause on lift, ticks, nothing stored, contrast as drawn at three steps, screenshots tests/out/a1-*.png) and glide-layout (heights 240, 300, 400 at 360 and 412 CSS px, insets or not), Glide added to every part that loops over the games. Results: tests/check.py 1659 PASS, 0 failures (was 1411); bricks-sim 242, catch-sim 199, putt-sim 88, stack-sim 112, haptics-native 19, glide-sim 110, 0 failures. Screenshots of the hub and Glide at 360x800, light and dark, looked at against docs/style-reference-glide.jpg: the layout, pieces and palette follow it; the mockup's thicker tide wave and larger buoys are drawn smaller on the 135 px grid.

Not verifiable headless (A1a): thumb travel in two directions, puck speed, how hard the crab feels, the three haptic ticks told apart, ten minutes of play on the phone. The scripted ten-minute runs are a fixture: the crab scored in 23 of 24 of them (three heights, eight seeds), not in every one. Deferred: A1a, A1b (no sky on the hub at logical height 240), A1c (the shell over the inlet in light).

Review: Opus 5.5 (claude-opus-5-5), a fresh agent that did not see the build. Checked the §6i Accept list and its Scene, Control, Physics, Bot, Haptics, Hub and Tests specs, the §2 hard rules, the diff to shared/ (pixel.js starCount defaults to undefined, so the games draw as before; tokens.js and theme.css only add), sw.js FILES and rlx-v25, the BACKLOG rows and this entry, and the screenshots tests/out/a1-*.png. Suites run independently before any fix: tests/check.py full, 1659 PASS, 0 failures (6 min 43 s); glide-sim 110, bricks-sim 242, catch-sim 199, putt-sim 88, stack-sim 112, haptics-native 19, all 0 failures. Findings:
(1) medium, fixed: the B4 check left out the sandcastles. tests/check.py excluded them as drawn with the comment "no piece can reach them", and tests/glide-sim.mjs did not list them; but the ring's lowest place (10 px above the bottom wall line) lies over a castle, and the shell beside a castle covers its pole and pennant. Measured: in light the pole (shade(sandWall)) left the ring at WCAG 1.97 and the shell at 1.97 to 3.12, the brick-row-6 pennant 2.45; in dark the castle highlight 2.74. Fix (games/glide/sim.js tableColours, which the hub card shares): pole in sandWall, pennant brick row 7, castle highlight toward white at least 0.28 (LOOK.castleHiMin; light unchanged at 0.48). glide-sim now measures the ring and shell on the castle body, highlight, pole, pennant and bottom band and the shell on a buoy; check.py measures the castles as drawn for the ring and shell and the buoys for the shell (3 new checks per theme). Weakest pairs now: light 3.12 (shell on the goal gap, unchanged), dark 3.03 (ring on the castle highlight). PLAN §6i build choices updated. With the old pole colour glide-sim fails (checked).
(2) nit, not fixed, for veto: the crab's top outline row (its limit is 10 px below the goal line) can touch the buoys' bottom rim row, one to three pixels of the same edge(coral) colour; the crab's body never reaches a buoy. Moving its limit one pixel down would change its play line; left as built.
(3) nit, not fixed: §6i says the first serve "of a session" goes to the player; the build serves the player first on every opening (nothing is kept between openings, and §2 says every opening starts fresh). Recorded here only.
Not found: no text, count, stored key, sound, HUD or pause marker; touches in the 24 CSS px band ignored; no colour literal outside tokens (the theme-color metas as on every page); dark theme live (onThemeChange, background keyed by theme); Bricks, Catch, Putt and Stack files untouched. The BACKLOG Done row claims nothing beyond headless runs and A1a lists the phone-only items.
After the fixes: glide-sim 110, 0 failures; tests/check.py --only glide,glide-sim,glide-layout,hub-grid,contrast-hub,contrast-hub-dark,theme,static 0 failures (the full suite was not run again; with the 6 new checks it counts 1665). Not verifiable here: everything in A1a (thumb travel, puck speed, the crab's feel, the ticks told apart, ten minutes on the phone).

## 2026-11-26: X40, X41, A1c, A1d, A1e (Android smoke, Stack check, Glide follow-ups)

Models that ran: main chat Sonnet 5.5, thin; builder Opus 5.5 (claude-opus-5-5); reviewer Opus 5.5 (claude-opus-5-5).

Built:
- X40: tools/android-smoke-check.py reads back-mode.txt first. On the gesture entry, a navigation_mode other than 2 prints its own FAIL (the overlay switch did not take: an emulator setup fault, not an app fault) and exits 3 without judging anything else; mode 2 prints a PASS and the run is judged as before; the key entry is unchanged. Tried on hand-made output folders only (mode 0: the message, exit 3; mode 2: on to the other checks); not run on CI.
- X41: tests/check.py run_stack, "a landed drop": when the offset tap snaps (within the 2 px snap distance), the check taps again on the tower that snap left, up to three more times, and prints an INFO line. games/stack/sim.js unchanged. No snap happened on that tap in this session's full run, so the retry path was not exercised.
- A1c: Glide's inlet is sea band 3 mixed toward foam by INLET_LIFT 0.46 (light) and INLET_LIFT_DARK 0 (dark keeps sea band 3), new amounts in shared/tokens.js as set field inletLift (no new colour, so theme.css is unchanged), given by sim.js tableColours as inlet and drawn by glide.js and the hub's Glide card. Re-measured in light: the shell's edge on the inlet 3.04 at worst (dusk; 2.48 before; 0.45 gives 3.00, so 0.46 is the smallest 0.01 step past it); the light inlet stays at least delta E 21.1 from the sand; the buoys clear it by delta E 20. Dark unchanged (shell 13.23 on it). The exception text is removed from PLAN §6i; glide-sim measures the shell and the buoys on the inlet in the standard, check.py reads the inlet's colour as drawn.
- A1d: the crab's top limit is 12 px below the goal line (sim.js SIM.crabClear 2; it was 10), so at its top limit the crab's outline keeps a clear row below a buoy's bottom row; glide-sim checks it at all seven sizes. bot.js is unchanged, so the crab's holding line (5 px below the limit) moves 2 px down with it. Keeping the line where it was (line gap 3) was tried and dropped: glide-sim's H400 ten-minute run then had no crab goal, and the crab scored in 84 of 96 runs. Over 96 scripted ten-minute runs (heights 240, 300, 400, seeds 1 to 32): before, the crab scored in 89, 271 crab and 829 player goals; after, in 91, 263 and 713. The runs diverge from the first changed step, so they are not comparable seed by seed.
- A1e: PLAN §6i Physics now says the first serve of every opening goes to the player, as §2 and the build; no code change.
- sw.js rlx-v26 (glide.js, sim.js, tokens.js and hub/cards.js changed). PLAN §6i build choices brought in line (mallets, the crab's line, the look, contrast, tests, the ten-minute runs).

Tests: bricks-sim 242, catch-sim 199, contrast.mjs (module, no output, exit 0), glide-sim 117 (was 110: seven crab-and-buoy checks), haptics-native 19, putt-sim 88, stack-sim 112, all 0 failures; tests/check.py full, 1665 PASS, 0 failures (6 min 51 s).

Not verifiable headless: X40 on the API 36 emulator in CI; X41's retry path; how the paler light inlet and the crab's lower limit look and feel on the phone (A1a).

Proposed: A1f, the shell running out over the sea strip after a goal (light 2.48 at worst, never measured).

Review: Opus 5.5 (claude-opus-5-5), a fresh agent that did not see the build. Checked the five rows against PLAN §2, §3, §6i, §7 and the diff; re-measured the contrast with its own WCAG and CIE76 code on the token values as drawn: light inlet #B4D6E3 at sunset to #A1BACC at dusk, the shell (best of edge, ring, face) 3.04 at worst (dusk, its edge), 0.45 would give 2.999; dark inlet is sea band 3, the shell's face 13.23 at worst; buoys clear the inlet by delta E 74 or more in both themes; the light inlet 21.05 or more from the sand. Crab and buoy: at the top limit the crab's top row is G + 5, a buoy's bottom row G + 3 (glide.js draws the buoy as a 7 px disc on the goal line), so one clear row. X40 re-run on hand-made folders: mode 0 gives the message and exit 3, mode 2 passes on. Findings:
(1) nit, fixed: A1f said the shell's low point on the strip is on sea band 3; re-measured, it is under WCAG 3 on every band at some step, 2.48 on band 3 at step 2 and 2.477 on band 2 at step 5. A1f reworded.
(2) nit, fixed: A1a still gave only the pre-A1d crab figure (23 of 24); the A1d figure (91 of 96) added.
(3) nit, fixed: docs/PLAY.md §5, Pedro's smoke-run guide, did not say what X40's new FAIL means; one sentence added. The docstring of tools/android-smoke-check.py rewrapped (one line ran to 160 characters).
Not found: no text, count, stored key, sound or colour literal added (INLET_LIFT is an amount; theme.css needs no mirror); light and dark both measured; Bricks, Catch, Putt and Stack files untouched, the new field on the token sets read only by Glide's tableColours; sw.js rlx-v26; no stale PLAN text (the A1c exception, the 10 px crab limit, the "of a session" serve and the hub card's sea-band-3 inlet are gone). The crab's start spot (4 px below its top limit) also moves 2 px down with A1d; not stated above, no rule covers it. The BACKLOG rows claim headless results only and say X40 and X41's retry path are unconfirmed.
Suites after the fixes: bricks-sim 242, catch-sim 199, contrast.mjs exit 0, glide-sim 117, haptics-native 19, putt-sim 88, stack-sim 112, all 0 failures; tests/check.py full, 1665 PASS, 0 failures, no X41 INFO line (no snap, so the retry path was again not exercised); after the doc edits, --only static 0 failures. Not verifiable here: X40 on the API 36 emulator in CI, X41's retry path, the paler inlet and the crab's lower limit on the phone (A1a).
