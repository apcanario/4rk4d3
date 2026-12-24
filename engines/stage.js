// Stage: a canvas that has the size of its box, and the frames in which the app draws on it.
// A page that is hidden gets no frames from the browser; they go on when it comes back.

/**
 * `size` fits the canvas to its box and gives the box, w by h in CSS pixels, and k: pixels of the canvas for each CSS pixel. Call it first in `draw`.
 * @typedef {{ start: () => void, stop: () => void, poke: () => void, size: () => { w: number, h: number, k: number } }} Stage
 */

/**
 * @param {HTMLCanvasElement} canvas
 * @param {{ draw: (g: CanvasRenderingContext2D, t: number, still: boolean) => void, scale?: number, fps?: number, box?: () => [number, number] }} how
 *   draw: one frame, at t ms of the page; `still` when no other comes by itself. scale: a share of the screen's pixels, 1 when it is not given. fps: at most so many frames in a second; none: each frame of the screen. box: the size in CSS pixels; none: that of the canvas on the page, which then needs a size from CSS
 * @returns {Stage | null} null where there is no canvas to draw on
 */
export function stage(canvas, { draw, scale = 1, fps = 0, box = () => [canvas.clientWidth, canvas.clientHeight] }) {
  const g = canvas?.getContext('2d');
  if (!g) return null;
  let on = false, asked = 0, last = -Infinity;
  const poke = () => { asked ||= requestAnimationFrame(frame); };
  /** @param {number} t */
  function frame(t) {
    asked = 0;
    try { if (!fps || t - last >= 1000 / fps - 2) { last = t; draw(/** @type {CanvasRenderingContext2D} */ (g), t, !on); } } finally { if (on) poke(); } // 2 ms: the frames of a screen are not even
  }
  return {
    start() { on = true; poke(); },
    stop() { on = false; },
    poke,
    size() {
      const [w, h] = box(), k = (globalThis.devicePixelRatio || 1) * scale, W = Math.max(1, Math.round(w * k)), H = Math.max(1, Math.round(h * k));
      if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; } // a new size clears the canvas and its settings
      return { w, h, k: W / (w || 1) };
    },
  };
}
