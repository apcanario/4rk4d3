// The frames of a game, on the toolkit's engine `stage`: one frame at a time,
// asked for only while something moves. The engine asks the browser and draws;
// what it does not tell (is a frame on its way?) and cannot do (take one back)
// is here. The canvas keeps the size that createScreen (pixel.js) gives it:
// the engine's own size() counts from CSS pixels, not from whole screen pixels.

import { stage } from '../engines/stage.js';

/**
 * Call it after createScreen, which must be the first to open the canvas.
 * @param {HTMLCanvasElement} canvas
 * @param {(now: number) => unknown} frame one frame at now, ms of the page; true when the next one must come
 */
export function createFrames(canvas, frame) {
  let asked = false;
  const frames = {
    /** Ask for one frame. False when one was on its way already. */
    ask() {
      if (asked) return false;
      asked = true;
      screen.poke();
      return true;
    },
    /** Take the frame back that was asked for. */
    drop() { asked = false; },
    get asked() { return asked; },
  };
  const screen = stage(canvas, {
    draw(_, now) {
      if (!asked) return; // it was taken back
      asked = false;
      if (frame(now)) frames.ask();
    },
  });
  return frames;
}
