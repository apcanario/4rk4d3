// RLX pixel layer (PLAN §3, §4): canvas setup, integer scaling, stepped-corner
// shapes, dither, the sunset scene, the shared input values, and page
// hygiene shared by every page.

import { LOGICAL_WIDTH, COLORS, SKY_BANDS, mix, shade, highlight, scenePalette, tokens } from './tokens.js';
import { SESSION, sceneStep } from './session.js';
import { inApp } from './native.js';

export const SEA_HEIGHT = 42;
export const SUN_RADIUS = 24;
export const MIN_HEIGHT = 240; // design for a logical height of 240 and up

// Shared input values (PLAN §2, §6a): one block for every game.
export const INPUT = Object.freeze({
  thumbTravel: 0.28, // a drag across this share of the screen width moves a paddle or boat end to end
  edgeIgnoreCssPx: 24, // a touch that begins this close to the left or right edge is ignored (the back gesture)
});

/** True if a pointer event begins within INPUT.edgeIgnoreCssPx of the left or right edge of the screen. */
export function atSideEdge(e) {
  const w = document.documentElement.clientWidth || innerWidth;
  return e.clientX < INPUT.edgeIgnoreCssPx || e.clientX > w - INPUT.edgeIgnoreCssPx;
}

/**
 * The drag sensitivity that carries a thing across `travel` logical px for a
 * thumb movement of INPUT.thumbTravel of the screen width (screenW, in the
 * same logical px the finger is measured in).
 */
export function thumbSensitivity(travel, screenW) {
  return travel / (INPUT.thumbTravel * screenW);
}

const motionQuery = typeof matchMedia === 'function' ? matchMedia('(prefers-reduced-motion: reduce)') : null;
export const reducedMotion = () => !!(motionQuery && motionQuery.matches);

/* ---------- screen: logical canvas, integer scale, centred ---------- */

/**
 * Bind a full-screen display canvas. draw(ctx, screen) paints the logical
 * 135 x H buffer; the buffer is then blitted at the largest integer scale that
 * fits the screen width in device pixels, centred, nearest-neighbour.
 */
export function createScreen(canvas, draw) {
  const view = canvas.getContext('2d', { alpha: false });
  const buffer = document.createElement('canvas');
  const ctx = buffer.getContext('2d', { alpha: false });
  const probe = document.createElement('div');
  probe.className = 'safe-probe';
  document.body.appendChild(probe);

  const screen = {
    W: LOGICAL_WIDTH,
    H: 0,
    scale: 1,
    ox: 0,
    oy: 0,
    safe: { top: 0, right: 0, bottom: 0, left: 0 },
    ctx,
    render,
    toLogical,
  };

  let devW = 0;
  let devH = 0;

  function measureSafe() {
    // A game in the hub's frame reads the hub's insets: the frame fills the
    // screen, and the insets are only reported to the top page.
    let p = /** @type {Element} */ (probe);
    try {
      const hub = window.top !== window && window.top.document.querySelector('.safe-probe');
      if (hub) p = hub;
    } catch (err) {
      p = probe;
    }
    const cs = p.ownerDocument.defaultView.getComputedStyle(p);
    const ratio = devW / Math.max(1, canvas.clientWidth); // device px per CSS px
    const conv = (v) => Math.ceil((parseFloat(v) || 0) * ratio / screen.scale);
    screen.safe = {
      top: conv(cs.paddingTop),
      right: conv(cs.paddingRight),
      bottom: conv(cs.paddingBottom),
      left: conv(cs.paddingLeft),
    };
  }

  function layout(w, h) {
    if (!w || !h) return;
    devW = w;
    devH = h;
    canvas.width = devW;
    canvas.height = devH;
    // Largest integer scale that fits the width; on a short or landscape
    // window, step down until the logical height reaches MIN_HEIGHT.
    let scale = Math.max(1, Math.floor(devW / LOGICAL_WIDTH));
    while (scale > 1 && Math.floor(devH / scale) < MIN_HEIGHT) scale--;
    screen.scale = scale;
    screen.H = Math.max(1, Math.floor(devH / scale));
    screen.ox = Math.floor((devW - LOGICAL_WIDTH * screen.scale) / 2);
    screen.oy = Math.floor((devH - screen.H * screen.scale) / 2);
    buffer.width = LOGICAL_WIDTH;
    buffer.height = screen.H;
    measureSafe();
    render();
  }

  function render() {
    if (!devW) return;
    ctx.imageSmoothingEnabled = false;
    draw(ctx, screen);
    present();
  }

  function present() {
    view.imageSmoothingEnabled = false;
    const { scale, ox, oy, H } = screen;
    const W = LOGICAL_WIDTH;
    const right = ox + W * scale;
    const bottom = oy + H * scale;
    // Device pixels left over around the centred image continue its edge
    // columns and rows, so the scene runs to the screen edges with no seams.
    if (ox > 0) view.drawImage(buffer, 0, 0, 1, H, 0, oy, ox, H * scale);
    if (right < devW) view.drawImage(buffer, W - 1, 0, 1, H, right, oy, devW - right, H * scale);
    if (oy > 0) view.drawImage(buffer, 0, 0, W, 1, 0, 0, devW, oy);
    if (bottom < devH) view.drawImage(buffer, 0, H - 1, W, 1, 0, bottom, devW, devH - bottom);
    view.drawImage(buffer, 0, 0, W, H, ox, oy, W * scale, H * scale);
  }

  function toLogical(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const dx = (clientX - rect.left) * (devW / rect.width);
    const dy = (clientY - rect.top) * (devH / rect.height);
    return { x: (dx - screen.ox) / screen.scale, y: (dy - screen.oy) / screen.scale };
  }

  function fallbackSize() {
    const dpr = window.devicePixelRatio || 1;
    layout(Math.round(canvas.clientWidth * dpr), Math.round(canvas.clientHeight * dpr));
  }

  let observed = false;
  if (typeof ResizeObserver === 'function') {
    try {
      const ro = new ResizeObserver((entries) => {
        const e = entries[entries.length - 1];
        const box = e.devicePixelContentBoxSize && e.devicePixelContentBoxSize[0];
        const dpr = window.devicePixelRatio || 1;
        const cw = e.contentRect.width * dpr;
        const ch = e.contentRect.height * dpr;
        // Trust the exact device-pixel box when it agrees with the DPR (it
        // does on phones); emulators can report it in CSS px instead.
        if (box && Math.abs(box.inlineSize - cw) <= 1 && Math.abs(box.blockSize - ch) <= 1) {
          layout(box.inlineSize, box.blockSize);
        } else {
          layout(Math.round(cw), Math.round(ch));
        }
      });
      ro.observe(canvas, { box: 'device-pixel-content-box' });
      observed = true;
    } catch (err) {
      observed = false;
    }
  }
  if (!observed) {
    addEventListener('resize', fallbackSize);
    fallbackSize();
  }
  addEventListener('pageshow', () => render());
  return screen;
}

/* ---------- shapes ---------- */

/** Rectangle with stepped corners; steps = how many pixels each corner is cut. */
export function steppedRect(ctx, x, y, w, h, color, steps = 1) {
  x = Math.round(x);
  y = Math.round(y);
  ctx.fillStyle = color;
  const n = Math.min(steps, Math.floor(h / 2), Math.floor(w / 2));
  for (let i = 0; i < n; i++) {
    const inset = n - i;
    ctx.fillRect(x + inset, y + i, w - inset * 2, 1);
    ctx.fillRect(x + inset, y + h - 1 - i, w - inset * 2, 1);
  }
  ctx.fillRect(x, y + n, w, h - n * 2);
}

/**
 * A rounded 8-bit body (PLAN §3): stepped-corner fill, a 1 px highlight line
 * just inside the top edge and a 1 px shade along the bottom. With rim (B4
 * contrast pass), a 1 px edge in that colour runs all round inside the same
 * w x h, and the body sits within it, so the size never changes.
 */
export function pixelBody(ctx, x, y, w, h, color, steps = 1, rim = null) {
  x = Math.round(x);
  y = Math.round(y);
  if (rim) {
    steppedRect(ctx, x, y, w, h, rim, steps);
    pixelBody(ctx, x + 1, y + 1, w - 2, h - 2, color, Math.max(1, steps - 1));
    return;
  }
  steppedRect(ctx, x, y, w, h, color, steps);
  const s = Math.min(steps, Math.floor(h / 2));
  ctx.fillStyle = shade(color);
  ctx.fillRect(x + s, y + h - 1, w - s * 2, 1);
  if (s > 1) {
    // follow the stepped corner up one row on each side
    ctx.fillRect(x + s - 1, y + h - 2, 1, 1);
    ctx.fillRect(x + w - s, y + h - 2, 1, 1);
  }
  ctx.fillStyle = highlight(color);
  const hi = s + 1;
  if (w - hi * 2 > 0) ctx.fillRect(x + hi, y + 1, w - hi * 2, 1);
}

/** One row of 1 px checker dither: colour b on every other pixel over a. */
export function ditherRow(ctx, x, y, w, a, b, phase = 0) {
  ctx.fillStyle = a;
  ctx.fillRect(x, y, w, 1);
  ctx.fillStyle = b;
  for (let i = (phase & 1); i < w; i += 2) ctx.fillRect(x + i, y, 1, 1);
}

/** Bands from top to bottom of a region, with a dither seam between bands. */
function bands(ctx, x, y, w, heights, colors) {
  let cy = y;
  for (let i = 0; i < heights.length; i++) {
    ctx.fillStyle = colors[i];
    ctx.fillRect(x, cy, w, heights[i]);
    if (i > 0) ditherRow(ctx, x, cy, w, colors[i], colors[i - 1], i);
    cy += heights[i];
  }
}

/* ---------- scene ---------- */

const CLOUDS = [
  [
    '........####........',
    '......########......',
    '..##############....',
    '.##################.',
    '####################',
    '.##################.',
  ],
  [
    '.....####.......',
    '...#########....',
    '.##############.',
    '################',
    '.##############.',
  ],
  [
    '......###.....',
    '....#######...',
    '.############.',
    '##############',
    '.############.',
  ],
];

function drawCloud(ctx, x, y, kind) {
  const rows = CLOUDS[kind % CLOUDS.length];
  ctx.fillStyle = COLORS.cloud;
  rows.forEach((row, r) => {
    const a = row.indexOf('#');
    const b = row.lastIndexOf('#');
    if (a >= 0) ctx.fillRect(Math.round(x) + a, Math.round(y) + r, b - a + 1, 1);
  });
}

// Glints: [x, row within sea, length]. Longer ones sit under the sun (in dark, the moon path).
// Exported for the checks (tests/catch-sim.mjs: no glint row is behind Catch's keel).
export const GLINTS = [
  [12, 6, 7], [86, 4, 22], [90, 9, 15], [84, 14, 10], [100, 14, 6],
  [30, 18, 5], [95, 20, 9], [118, 23, 6], [93, 27, 5], [8, 30, 6],
  [60, 34, 4], [110, 37, 5],
];

// Stars for the last steps of the ramp: [x, fraction down the page's open
// sky]. starsFromStep shows the first pair; each later step adds a pair.
const STARS = [
  [22, 0.05], [116, 0.6], [66, 0.32], [127, 0.95], [5, 0.75], [86, 0.9],
];

function drawStar(ctx, x, y) {
  ctx.fillStyle = COLORS.star;
  ctx.fillRect(x - 1, y, 3, 1);
  ctx.fillRect(x, y - 1, 1, 3);
}

// Row D1: at night the stars are out from the first step: this many, and the
// last steps add theirs on top, up to all of them.
const NIGHT_STARS = 4;

/** Stars shown at a scene step (in the dark theme, from the first step on). */
export function starsAt(step) {
  const dusk = Math.max(0, Math.min(STARS.length, (step - SESSION.starsFromStep + 1) * 2));
  return isNight() ? Math.min(STARS.length, NIGHT_STARS + dusk) : dusk;
}

/** True while the dark theme is active (row D1). */
export function isNight() {
  return tokens().name === 'dark';
}

/**
 * The rows of the sun (light) or the crescent moon (dark) on a horizon: a
 * disc of radius r centred on the horizon at x cx, sunk by sink px, drawn
 * only above the horizon and not above top. Returns [x, y, w] runs. The
 * crescent is the disc less a disc of 0.95 r set 0.45 r left and 0.3 r up,
 * so its lit edge is on the right (row D1: a crescent moon where the sun is).
 */
export function sunRuns(cx, horizon, r, sink, top = -Infinity, night = isNight()) {
  const out = [];
  const bx = cx - Math.round(r * 0.45);
  const by = horizon + sink - Math.round(r * 0.3);
  const br = r * 0.95;
  for (let dy = 1 + sink; dy <= r; dy++) {
    const half = Math.round(Math.sqrt(r * r - (dy - 0.5) * (dy - 0.5)));
    const y = horizon - (dy - sink);
    if (half <= 0 || y < top) continue;
    if (!night) {
      out.push([cx - half, y, half * 2]);
      continue;
    }
    let run = null;
    for (let x = cx - half; x < cx + half; x++) {
      const lit = Math.hypot(x + 0.5 - bx, y + 0.5 - by) > br;
      if (lit && run) run[2]++;
      else if (lit) out.push((run = [x, y, 1]));
      else run = null;
    }
  }
  return out;
}

/**
 * Paint the scene (PLAN §3 Scene, §2b) over the whole buffer at a phase of
 * the exit ramp, 0 (sunset) to 1 (dusk), drawn in flat steps: the sky and
 * sea bands are a flat mix toward the dusk tokens, the sun sinks below the
 * horizon, and white stars show in the last steps.
 * clouds: array of [x, y] in logical px. stars: [y0, y1], the open sky the
 * stars are spread over. glints: optional extra glint dashes [x, y, length]
 * in page px (the hub's). starCount: optional, at most this many stars (the
 * hub's, when its sky is too short for them). Returns { horizon, step }.
 */
export function drawScene(ctx, W, H, {
  clouds = defaultClouds(H), sunX = 96, phase = 0, stars: starSky = null, seaHeight = SEA_HEIGHT,
  sunRadius = SUN_RADIUS, glintDepth = SEA_HEIGHT, glints: extraGlints = null, starCount = undefined,
} = {}) {
  // seaHeight, sunRadius, glintDepth: the games use the defaults; the hub (row H2)
  // raises the horizon so its cards sit on the sea (the sea bands keep the same
  // proportions), sizes the sun to its sky and keeps the glints to the open strip.
  const horizon = H - seaHeight;
  const step = sceneStep(phase);
  const t = step / SESSION.sceneSteps;
  const pal = scenePalette(t);

  // Sky: 10 flat bands sky-top to sky-bottom, dither seam between bands.
  const skyH = [];
  for (let i = 0; i < SKY_BANDS; i++) {
    const y0 = Math.round((i * horizon) / SKY_BANDS);
    const y1 = Math.round(((i + 1) * horizon) / SKY_BANDS);
    skyH.push(y1 - y0);
  }
  bands(ctx, 0, 0, W, skyH, pal.sky);

  const [s0, s1] = starSky || [Math.round(horizon * 0.1), Math.round(horizon * 0.6)];
  // starCount: at most this many stars (row A1: the hub's sky can give way to its cards); the games pass none.
  const stars = starCount === undefined ? starsAt(step) : Math.min(starsAt(step), starCount);
  for (let i = 0; i < stars; i++) drawStar(ctx, STARS[i][0], Math.round(s0 + STARS[i][1] * (s1 - s0)));

  for (let i = 0; i < clouds.length; i++) drawCloud(ctx, clouds[i][0], clouds[i][1], i);

  // Sun: pale half-disc of radius 24 on the horizon, right of centre; it
  // sinks with the steps and is below the horizon at the last one. In the
  // dark theme it is a crescent moon in the same place, sinking the same way.
  const sink = Math.round(t * sunRadius);
  ctx.fillStyle = COLORS.sun;
  for (const [x, y, w] of sunRuns(sunX, horizon, sunRadius, sink)) ctx.fillRect(x, y, w, 1);

  // Sea: three bands with dither seams and pale glint dashes.
  const seaH = seaSplit(seaHeight); // 13, 14, 15 for the games' 42 rows
  bands(ctx, 0, horizon, W, seaH, pal.sea);
  ctx.fillStyle = mix(COLORS.sun, pal.sea[0], 0.15);
  for (const [gx, gy, len] of GLINTS) {
    if (gy < Math.min(glintDepth, seaHeight - 1)) ctx.fillRect(gx, horizon + gy, Math.min(len, W - gx), 1);
  }
  // glints: extra dashes [x, y, length] at page positions (the hub's sea round its cards); the games pass none.
  if (extraGlints) for (const [gx, gy, len] of extraGlints) ctx.fillRect(gx, gy, len, 1);
  return { horizon, step };
}

/** The three sea bands for a sea of h rows, in the game's 13 : 14 : 15 proportions. */
export function seaSplit(h) {
  const a = Math.round((h * 13) / SEA_HEIGHT);
  const b = Math.round((h * 27) / SEA_HEIGHT);
  return [a, b - a, h - b];
}

export function defaultClouds(H) {
  const horizon = H - SEA_HEIGHT;
  return [
    [92, Math.round(horizon * 0.36)],
    [10, Math.round(horizon * 0.5)],
    [40, Math.round(horizon * 0.7)],
  ];
}

/* ---------- hit areas (the hub's cards) ---------- */

/** Logical point inside a rect, with optional padding for the thumb. */
export function hitTest(p, r, pad = 0) {
  return p.x >= r.x - pad && p.x < r.x + r.w + pad && p.y >= r.y - pad && p.y < r.y + r.h + pad;
}

/** Publish hit rects in CSS px on the canvas, so automated tests can find them. */
export function publishHits(canvas, screen, rects) {
  const rect = canvas.getBoundingClientRect();
  const k = rect.width / canvas.width; // CSS px per device px
  const out = {};
  for (const [id, r] of Object.entries(rects)) {
    out[id] = {
      x: rect.left + (screen.ox + (r.x + r.w / 2) * screen.scale) * k,
      y: rect.top + (screen.oy + (r.y + r.h / 2) * screen.scale) * k,
    };
  }
  canvas.dataset.hits = JSON.stringify(out);
  canvas.dataset.layout = JSON.stringify({ W: screen.W, H: screen.H, scale: screen.scale, rects });
}

/* ---------- page hygiene and install ---------- */

/**
 * Nothing is stored (PLAN §2): remove every rlx.* key an earlier build left in
 * localStorage or sessionStorage. Run at every start, since a first run cannot
 * be told without storing something. Other apps on the same origin are left alone.
 */
export function clearStored() {
  for (const name of ['localStorage', 'sessionStorage']) {
    try {
      const store = window[name];
      for (let i = store.length - 1; i >= 0; i--) {
        const k = store.key(i);
        if (k && k.startsWith('rlx.')) store.removeItem(k);
      }
    } catch (err) {
      /* storage unavailable: nothing to clear */
    }
  }
}

/** No long-press menu, no zoom, no selection; clear old keys; register the service worker. */
export function initPage() {
  clearStored();
  const stop = (e) => e.preventDefault();
  addEventListener('contextmenu', stop);
  addEventListener('selectstart', stop);
  addEventListener('dblclick', stop);
  addEventListener('touchmove', (e) => { if (e.touches.length > 1 || /** @type {any} */ (e).scale > 1) e.preventDefault(); }, { passive: false });
  addEventListener('touchstart', (e) => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
  addEventListener('wheel', (e) => { if (e.ctrlKey) e.preventDefault(); }, { passive: false });

  // Not in the Android app (PLAN §6f): its files are in the APK and sw.js is not shipped there.
  if ('serviceWorker' in navigator && isSecureContext && !inApp()) {
    const swUrl = new URL('../sw.js', import.meta.url);
    const scope = new URL('../', import.meta.url);
    navigator.serviceWorker
      .register(swUrl.href, { scope: scope.pathname, updateViaCache: 'none' })
      .catch(() => {});
    // The cache is first, so a new version used to show only from the launch after it installed.
    // When a new worker takes over a page that an old one controlled, load the page again, once.
    if (navigator.serviceWorker.controller) {
      let again = false;
      navigator.serviceWorker.addEventListener('controllerchange', () => {
        if (again) return;
        again = true;
        location.reload();
      });
    }
  }
}
