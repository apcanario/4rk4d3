# The proof of the front: `npm run front`

It opens the app in Chromium with a clock that stands still, a fixed chance and a finger, and writes down what the app does. The record in `record/run.txt.gz` is of the commit in its first line. A check compares each line. The way of work is that of apcanario/esc and apcanario/rdr.

- **What a line holds:** each frame that is drawn (when, each call to the canvas with its numbers), the state of the game after it, each vibration with its time, and the pixels of the canvas at the named moments. `photo` is the page as a person sees it.
- **The runs** (`runs.mjs`): the hub, Bricks and Pool at three sizes with whole pixels (720x1280 at scale 5, 1082x2402 at 8, 2100x945 on its side), a real phone of 1080 pixels, a very small and a very large screen; one and two fingers, the edges, a lifted and a taken finger, back, another app in front (also a turn and other colours then), an error in one frame, a turn, light and dark, reduced motion, screens of 30 to 120 Hz, the Android app's own vibration, and no network.
- **Commands:** at the top of `front.mjs`. `npm run front -- plant` puts 33 faults in the app, one at a time. Each must be found; an app that does not start proves nothing and is red.
- **Not proven here:** a real phone, a page that the browser itself brings back from its memory, how a vibration feels, a real GPU.

The record is never made again to turn a red check green. When a change of the app is wanted, the pull request makes the record again from its own commit (`write <commit>`), and the changelog names each run that differs.

## The known faults of today
Named, not repaired. The record holds them, so a repair is a change that the check shows.

1. Repaired on 2026-12-24 (row 27): the hub asked for 60 frames in a second also behind an open game, and with reduced motion.
2. The hub is meant to draw 20 frames in a second. A frame that comes 0.1 ms early is left out, so a real screen near 60 Hz gives fewer: 15 at 60.2 Hz.
3. Repaired on 2026-12-24 (row 28): with two fingers on two cards, the game of the second finger opened. The first finger wins now.
4. After another app was in front, a finger that is still down moves nothing in Bricks until it lifts (run `bricks: behind another app`).
5. A turn of the phone during a shot in Pool gives a fresh rack, and the shot is lost (run `pool: the phone is turned`).
6. With no network, a wrong address inside a folder (`/not/there.html`) gives an empty page: the hub is served there, and its files are looked for in the wrong folder (run `offline`).
7. A vibration that the browser refuses still counts for the 40 ms, so the next one can be left out (run `vibration: refused`).
8. An edge of the screen (a camera, a bar) that the phone reports only after the page has loaded is heard at the next new size of the canvas, not at once. Seen in an emulation, not on a phone. The engine can hear it, but in Pool a new edge means a fresh rack.
9. Pool: what is left over above and under the picture (1 to 3 pixels of the screen on some sizes) is stretched over the whole width, so a pocket goes on there a few pixels to the side. It is in the engine `stage` (row 29).
