# The parts of rlx that are its own: a map for the next session

Row RLX-3, 2026-12-24: the pixel stage, the frames and the vibration of the Android app are in the toolkit now, and rlx uses them. Lines and files below are of before that.

2026-12-24, row RLX-1. A map only: nothing here is moved. File and line are of the commit that brings this file. "Toolkit" is `apcanario/toolkit` at `10a9068`. Size: S is under an hour, M is one session, L is more.

| Part | Where | Behaviour (another app could use it) | Look and data (stay in rlx) | Verdict | Size |
|---|---|---|---|---|---|
| **Pixel stage** | `shared/pixel.js:44` `createScreen`, `:88` `layout`, `:115` `present`, `:130` `toLogical`, `:142` to `:169` | a small picture, 135 pixels wide, on whole steps of screen pixels; the step goes down until 240 rows fit; the rest at the sides goes on with the last column and row; the exact pixels of a real phone; a place of the finger in picture pixels; the safe edges | the number 135, the 240 rows | **to the toolkit, when a second app needs it**: as an addition to `stage`, or as an engine `pixel-stage` beside it. rlx is the only one today, and the rule asks for two | M |
| **Stepped shapes** | `shared/pixel.js:176` `steppedRect`, `:195` `pixelBody`, `:218` `ditherRow` | a box with corners in steps, a body with a light and a dark line, a row of dots | the amounts of light and dark (`shared/tokens.js`) | look: **stay**. The rlx front of the toolkit draws its own in CSS | S |
| **Frames only while something moves** | `shared/frames.js:14` | one frame at a time; the game says if the next one must come; a frame can be taken back | none | **to the toolkit**, as three small additions to `stage`: see below | S |
| **Pull to shoot** | rule `games/pool/sim.js:126` `pullShot`; finger `games/pool/pool.js:287` to `:328`; line of aim `games/pool/sim.js:257`; drawing `games/pool/pool.js:163`, `:181` | pull back anywhere, let go to shoot the other way; a short pull is no shot; the power has a cap and a curve, the aim goes on after the cap; one finger; the system can take it | the two coral rings, the dots, the ghost ball | behaviour: **a helper for a second game**, `pullShot` is pure and can go as it is. Look: stay | S |
| **Paddle under a thumb** | `shared/pixel.js:30` `thumbSensitivity`, `:14` `INPUT`; finger `games/bricks/bricks.js:296` to `:331`; rule `games/bricks/physics.js:425` | a drag anywhere moves a thing from end to end in 28 percent of the screen; nothing jumps to the finger; the second finger takes over when the first lifts | the paddle, the field | behaviour: **a helper**, near to `slider.js` of the library, which goes to the finger and not along with it. Wait for a second user | S |
| **Pause when the finger lifts** | `games/bricks/bricks.js:283` `pause`, `:296` to `:307` the 250 ms, `:323` `lift`, `:337` `sleep` | the finger is the play button; 250 ms to find the ball again; hidden is paused; it does not go on by itself | the 250 ms | behaviour: **stay**. It is 30 lines and tied to the loop of one game | S |
| **Hub of cards with live pictures** | `hub/main.js:65` to `:135`; layout `hub/cards.js:51`, `:82`; pictures `:311`, `:323` | a page opens in a frame over the hub, made at the touch, shown at the lift, gone with back; the vibration works from the first touch; the clock lives on in the hub | the cards, the sky, the gulls, the boat, the crab (`hub/life.js`) | the opening: **a note in the toolkit, not a part**, one user. The pictures: stay | M |
| **Edge of the back gesture** | `shared/pixel.js:20` `atSideEdge` | a touch that begins within 24 CSS pixels of a side does nothing | the 24 | **a helper**: each app for Android with a drag over the whole screen has the same need | S |
| **One clock for all games** | `shared/session.js:69` `connect`, `:43`, `:55` | counts active play, in memory only, for the hub and its frames; begins again after 5 minutes away | sunset to dusk in 10 minutes | **stay**: an idea of this app | - |
| **Vibration of the Android app** | `shared/native.js:44`, `shared/haptics.js:21` | the plugin of the hub's bridge first, that of the page second; one call for each 40 ms | none | **to the toolkit**: `haptics-native.js`, with the names of `haptics`. The plugin's name comes from the app | S |

## What the engine `stage` has not got
rlx takes it as it is, for the frames. It keeps its own code for these, and each is a reason:
1. **Whole pixels.** `size()` counts from CSS pixels times the pixels of the screen, rounded. A phone of 1080 pixels is 411.43 CSS pixels wide, and `clientWidth` says 411: that gives 1079, one short, and each big pixel is drawn uneven. The browser says the true number in `devicePixelContentBoxSize`. There is no small picture that is blown up in whole steps, and no `toLogical`; `docs/plans/2026-12-23-stacks.md` had both in its interface (`buffer`, `toLogical`).
2. **Is a frame on its way?** Pool sets its clock when it asks for the first frame, and not when one is coming already. `poke()` could say it: true when it asked, false when not.
3. **Take a frame back.** After another app was in front, the old frame must not count. `stop()` lets it come.
4. **Draw now.** A turn of the phone empties the canvas, so the picture must be drawn before the browser shows it, not in the next frame. rlx draws by itself there.
5. **The rate.** `fps` lets a frame come 2 ms early. The hub wants 50 ms or more, so it draws less often on some screens. With `fps: 20` the hub would be a little smoother than today: a change for Pedro to want, not a repair to slip in.

## What the service worker of the template has not got
Measured with the network cut (`tests/front/runs.mjs`, `offline`). rlx keeps `sw.js`.
1. **The cache first.** The template asks the network first, so each start waits for it.
2. **A folder without its slash**, `/games/pool`: the template gives no page, rlx goes to `/games/pool/`.
3. **An address that is not there**: the template gives no page, rlx gives the hub.
4. **A name for each app.** The template throws away each cache that begins with `shell-`. All apps of `apcanario.github.io` share one place for caches, so one app would empty the cache of the next. rlx takes only `rlx-`.
5. **Fresh files at the install.** rlx asks with `cache: 'reload'`; the template can take a file that is ten minutes old from the browser's own cache.

## For the next session
1. `npm run front` holds all of it: each frame, each vibration, each finger. Begin there.
2. Order, if it is worth it: `haptics-native.js`, then points 2 to 4 of `stage`, then the pixel stage. rlx loses `shared/frames.js` with the second.
