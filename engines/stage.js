// Stage: a canvas that has the size of its box, and the frames in which the app draws on it.
// A page that is hidden gets no frames from the browser; they go on when it comes back.

/**
 * `size` fits the canvas to its box and gives the box, w by h in CSS pixels, and k: pixels of the canvas for each CSS pixel. Call it first in `draw`.
 * @typedef {{ start: () => void, stop: () => void, poke: () => boolean, drop: () => void, draw: () => void, readonly asked: boolean, size: () => { w: number, h: number, k: number } }} Stage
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
  let on = false, asked = 0, last = -Infinity, time = -Infinity;
  const poke = () => { if (asked) return false; asked = requestAnimationFrame(frame); return true; };
  /** @param {number} t */
  const paint = t => { time = Math.max(time, t); draw(/** @type {CanvasRenderingContext2D} */ (g), time, !on); }; // a frame has the time at which the screen began it: that can be before a draw() of the same moment
  /** @param {number} t */
  function frame(t) {
    asked = 0;
    try { if (!fps || t - last >= 1000 / fps - 2) { last = t; paint(t); } } finally { if (on) poke(); } // 2 ms: the frames of a screen are not even
  }
  return {
    start() { on = true; poke(); },
    stop() { on = false; },
    poke,
    drop() { on = false; if (asked) cancelAnimationFrame(asked); asked = 0; },
    draw() { paint(performance.now()); },
    get asked() { return asked > 0; },
    size() {
      const [w, h] = box(), k = (globalThis.devicePixelRatio || 1) * scale, W = Math.max(1, Math.round(w * k)), H = Math.max(1, Math.round(h * k));
      if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; } // a new size clears the canvas and its settings
      return { w, h, k: W / (w || 1) };
    },
  };
}

/**
 * w by h: the pixels of the small picture. k: the pixels of the screen for each of them, a whole number. x, y: where the picture begins on the canvas, in pixels of the screen. safe: how many pixels of the picture, from each side of the canvas, a rounded corner, a camera or the bar of the phone can cover.
 * @typedef {{ w: number, h: number, k: number, x: number, y: number, safe: { top: number, right: number, bottom: number, left: number } }} Picture
 */

/**
 * A small picture that fills the canvas in whole steps, so that each of its pixels is a square of the same size. It is drawn again when the canvas gets another size; for the frames, give the same canvas to stage() after this, and call render() in its draw.
 * @param {HTMLCanvasElement} canvas it needs a width and a height from CSS, and no border and no padding
 * @param {{ draw: (g: CanvasRenderingContext2D, size: Picture) => void, width: number, rows?: number, edges?: () => number[] }} how
 *   draw: paints the small picture, all of it. width: how many pixels wide it is, always. rows: at least so many pixels high, if the screen can; the step gets smaller for it. edges: the safe edges [top, right, bottom, left] in CSS pixels; none: those that the browser says for this page, and a change of them is heard
 * @returns {{ render: () => void, at: (x: number, y: number) => { x: number, y: number }, size: () => Picture } | null} null where there is no canvas to draw on, or no ResizeObserver
 */
export function pixelStage(canvas, { draw, width, rows = 1, edges }) {
  const view = canvas?.getContext('2d', { alpha: false });
  if (!view || !globalThis.ResizeObserver) return null;
  const small = document.createElement('canvas'), g = /** @type {CanvasRenderingContext2D} */ (small.getContext('2d', { alpha: false }));
  /** @type {Picture} */
  let size = { w: width, h: 0, k: 1, x: 0, y: 0, safe: { top: 0, right: 0, bottom: 0, left: 0 } };
  let W = 0, H = 0, css = 1;                                               // the canvas: pixels of the screen, and its width in CSS pixels

  const probe = edges ? null : document.createElement('div');
  if (probe) { // the browser says the edges only to CSS: here as a padding. The size is another sum for each of them, so that a change is heard, also a half turn of the phone, which swaps two
    const [top, right, bottom, left] = ['top', 'right', 'bottom', 'left'].map(side => `env(safe-area-inset-${side},0px)`);
    probe.style.cssText = `all:initial;display:block;position:fixed;top:0;left:0;visibility:hidden;pointer-events:none;padding:${top} ${right} ${bottom} ${left};width:calc(${left} + 2*${right});height:calc(${top} + 2*${bottom})`;
    (document.body || document.documentElement).appendChild(probe);
    edges = () => { const s = getComputedStyle(probe); return [s.paddingTop, s.paddingRight, s.paddingBottom, s.paddingLeft].map(parseFloat); };
  }

  /** @param {number} toW @param {number} toH @param {number} toCss */
  function layout(toW, toH, toCss) {
    const inset = /** @type {() => number[]} */ (edges)();                 // first: when the app's own throws, nothing has changed
    W = toW; H = toH; css = toCss;
    const k = Math.max(1, Math.min(Math.floor(W / width), Math.floor(H / rows))), h = Math.max(1, Math.floor(H / k));
    const [top, right, bottom, left] = inset.map(v => Math.max(0, Math.ceil((v || 0) * W / css / k - 0.01))); // 0.01: 84.0001 pixels are 12 steps of 7, not 13
    canvas.width = W; canvas.height = H; small.width = width; small.height = h;
    size = { w: width, h, k, x: Math.floor((W - width * k) / 2), y: Math.floor((H - h * k) / 2), safe: { top, right, bottom, left } };
    render();                                                              // now: a new size has cleared the canvas, and the browser shows it before the next frame
  }
  function render() {
    if (!W) return;
    g.imageSmoothingEnabled = false;
    draw(g, size);
    const { w, h, k, x, y } = size, right = x + w * k, bottom = y + h * k, to = /** @type {CanvasRenderingContext2D} */ (view);
    to.imageSmoothingEnabled = false;
    // the picture, and what is left over round it: each side goes on with the last column or row beside it, each corner with the pixel in it
    for (const [sy, sh, top, high] of [[0, h, y, h * k], [0, 1, 0, y], [h - 1, 1, bottom, H - bottom]])
      for (const [sx, sw, left, wide] of [[0, 1, 0, x], [w - 1, 1, right, W - right], [0, w, x, w * k]])
        if (wide > 0 && high > 0) to.drawImage(small, sx, sy, sw, sh, left, top, wide, high);
  }

  const watch = new ResizeObserver(list => {
    let toW = W, toH = H, toCss = css;
    for (const e of list) if (e.target === canvas) {
      const ratio = globalThis.devicePixelRatio || 1, w = e.contentRect.width * ratio, h = e.contentRect.height * ratio, exact = e.devicePixelContentBoxSize?.[0];
      if (!w || !h) return;                                                // not shown: the last picture stays
      const sure = exact && Math.abs(exact.inlineSize - w) <= 1 && Math.abs(exact.blockSize - h) <= 1; // an emulated phone says CSS pixels here
      toW = sure ? exact.inlineSize : Math.max(1, Math.round(w)); toH = sure ? exact.blockSize : Math.max(1, Math.round(h)); toCss = e.contentRect.width;
    }
    if (toW) layout(toW, toH, toCss);
  });
  try { watch.observe(canvas, { box: 'device-pixel-content-box' }); } catch { watch.observe(canvas); } // Safari, and Chrome before 84
  if (probe) watch.observe(probe);

  return {
    render,
    at(x, y) { const r = canvas.getBoundingClientRect(); return { x: ((x - r.left) * (W / (r.width || 1)) - size.x) / size.k, y: ((y - r.top) * (H / (r.height || 1)) - size.y) / size.k }; },
    size: () => size,
  };
}
