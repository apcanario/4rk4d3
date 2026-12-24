---
id: 29-the-strip-above-and-under-the-picture-is-a-few-p
type: code
size: S
state: done
blocked_by: []
touches: engines/
needs_pedro:
place:
model:
done_when: the engine is taken again, and the strip lines up at 393 x 873 with ratio 3
claim:
closed: 2026-12-24
waits_for: toolkit: pixelStage draws the top and bottom strips over the width of the picture, from its x, and then the corners
---

# The strip above and under the picture is a few pixels to the side

Known fault 9 of tests/front/README.md. In pixelStage (stage.js) the first and last row are drawn from 0 over W; they must be drawn from x over w * k. Then the record of the front is made again.
