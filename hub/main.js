import { INPUT, createScreen, drawScene, initPage, hitTest, publishHits, atSideEdge } from '../shared/pixel.js';
import { sessionClock, phaseOf, sceneStep } from '../shared/session.js';
import { stage } from '../engines/stage.js';
import { CARDS, gridLayout, hubScene, windowOf, drawCard } from './cards.js';
import { onThemeChange } from '../shared/tokens.js';
import { LIFE, driftClouds, shimmer, drawSceneLife } from './life.js';

initPage();

// The hub is the two game cards and nothing else (docs/V2.md §5): two framed
// windows onto the games side by side over the sunset scene. No text of any kind.

const clock = sessionClock(); // the one session clock: the hub holds it, the games it opens share it
let pressed = null; // the card under the finger
let finger = null; // the one finger that pressed it: another one opens and stops nothing
let grid = null;
let said = false;

// The hub is alive: clouds drift, gulls and a boat cross the sky, the sea glitters, the cards ride the swell,
// each card's picture moves. tm is the hub's own clock in seconds; reduced motion keeps it at 0, the still picture.
const still = matchMedia('(prefers-reduced-motion: reduce)');
let tm = 0;

/** The side band where a touch is ignored (INPUT.edgeIgnoreCssPx), in logical px from the canvas's own edge. */
function edgeBand(s) {
  const ratio = canvas.width / Math.max(1, canvas.clientWidth); // device px per CSS px
  return Math.max(0, Math.ceil((INPUT.edgeIgnoreCssPx * ratio - s.x) / s.k));
}

function draw(ctx, s) {
  grid = gridLayout(s.w, s.h, s.safe, edgeBand(s));
  // The hub never advances the clock; it shows the phase it stands at.
  const phase = phaseOf(clock.active);
  // The sky above the low grid is the picture: the horizon sits just above the
  // cards, the sun on it, clouds and (at the last steps) stars above (§5a).
  const scene = hubScene(grid, s.safe);
  const m = still.matches ? 0 : tm;
  drawScene(ctx, s.w, s.h, { ...scene, phase, clouds: driftClouds(scene.clouds, s.w, m), glints: shimmer(scene.glints, m) });
  drawSceneLife(ctx, s.w, grid.horizon, s.safe.top, m);
  const step = sceneStep(phase);
  canvas.dataset.scene = String(step);
  canvas.dataset.tm = m.toFixed(2);
  const windows = {};
  for (const c of CARDS) {
    drawCard(ctx, c.id, grid.cards[c.id], step, pressed === c.id, m);
    windows[c.id] = windowOf(grid.cards[c.id]);
  }
  canvas.dataset.grid = JSON.stringify({ ...grid, windows, edge: edgeBand(s), safe: s.safe, stars: scene.stars, starCount: scene.starCount ?? null, clouds: scene.clouds, sunX: scene.sunX, sunRadius: scene.sunRadius, glints: scene.glints });
  publishHits(canvas, s, grid.cards);
  if (!said) console.log('release: page ready'); // the release check waits for this line (scripts/release/smoke.sh): the hub is drawn
  said = true;
}

const canvas = /** @type {HTMLCanvasElement} */ (document.getElementById('screen'));
const screen = createScreen(canvas, draw);
// Row D1: the phone switched between light and dark: the hub draws everything from the tokens each time, so it just redraws, on the next frame.
onThemeChange(() => requestAnimationFrame(() => screen.render()));

/* ---------- opening a game: a fresh frame over the hub ---------- */

// The game is made on the card's touch, so the tap that opens it also counts
// as the game page's own tap (Chrome lets a page vibrate only after one); it
// shows when the touch lifts on the card, with a history entry, so the
// Android back gesture returns here. Going back removes the frame: the next
// opening is a fresh game. The page itself never leaves the hub, so the
// session clock lives on in memory across games.
let game = null; // { el, id, shown, fingers: those that are down in the game, to: its canvas, when its page is there, early: the fingers that came before that, each with its first and its last event }

function prepare(t) {
  discard();
  const el = document.createElement('iframe');
  el.className = 'game';
  el.title = t.name;
  el.src = t.href;
  el.style.pointerEvents = 'none'; // until its page is there: Chromium gives the hub no pointer events any more when a page is swapped under a finger
  document.body.appendChild(el);
  const g = { el, id: t.id, shown: false, fingers: new Set(), to: null, early: new Map() };
  game = g;
  el.addEventListener('load', () => {
    const to = el.contentDocument && el.contentDocument.getElementById('screen');
    if (!to) return; // no game came (no network, an error): the touches stay with the hub, and back works
    // Pointers, not touches: with another finger on the hub, the hub gets the touch and the game the pointer.
    const count = (e) => {
      if (!e.isTrusted) return; // a finger that the hub hands on: it is on the hub
      if (e.type === 'pointerdown') g.fingers.add(e.pointerId);
      else g.fingers.delete(e.pointerId);
      if (game !== g && !g.fingers.size) el.remove(); // it was left with a finger down: see discard()
    };
    for (const type of ['pointerdown', 'pointerup', 'pointercancel']) el.contentWindow.addEventListener(type, count, { capture: true, passive: true });
    // The game measures its screen in the first frame after this one, and leaves out a touch before that.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (game !== g) return;
      g.to = to;
      el.style.pointerEvents = '';
      for (const [first, last] of g.early.values()) {
        hand('pointerdown', first);
        if (last !== first) hand('pointermove', last);
      }
    }));
  });
}

/** The game hears a finger of the hub. */
function hand(type, e) {
  const { pointerId, pointerType, isPrimary, clientX, clientY, buttons } = e;
  if (game.to) game.to.dispatchEvent(new PointerEvent(type, { pointerId, pointerType, isPrimary, clientX, clientY, buttons, bubbles: true, cancelable: true }));
}

/** A finger that came down over a game before its page was there: the hub has it until it lifts, and hands it on. True if e is of such a finger. */
function early(e) {
  if (!game || !game.early.has(e.pointerId)) return false;
  if (e.type === 'pointermove') game.early.get(e.pointerId)[1] = e;
  else game.early.delete(e.pointerId);
  hand(e.type, e);
  return true;
}

function show() {
  game.shown = true;
  game.el.classList.add('shown');
  document.body.dataset.game = game.id;
  wake();
  history.pushState({ rlx: game.id }, '');
}

/** The game goes. With a finger still down in it, it stops and is not seen, and its frame goes when that finger lifts: Chromium gives the page no pointer events any more when a frame is taken away under a touch. */
function discard() {
  if (!game) return;
  const { el, fingers } = game;
  game = null;
  delete document.body.dataset.game;
  if (!fingers.size) { el.remove(); return; }
  el.classList.remove('shown');
  el.contentWindow.dispatchEvent(new Event('pagehide'));
}

addEventListener('popstate', () => {
  if (game && game.shown) {
    discard();
    wake();
    screen.render();
  }
});
// Reopened on a game's history entry (a reload): the hub shows, with no game.
// The entry is left behind with one back, so the first back gesture after a reload does not land on the hub again.
if (history.state && history.state.rlx) history.back();

function targetAt(e) {
  const p = screen.at(e.clientX, e.clientY);
  for (const c of CARDS) if (hitTest(p, grid.cards[c.id], 2)) return c.id;
  return null;
}

// Pointers, never `click`: after a quick stroke Chromium gives the next tap no click (tests/check.py, part strokes).
canvas.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  if (pressed || atSideEdge(e)) return; // the back gesture's band: a touch that begins here opens nothing
  if (game && game.shown) { // its page is on its way
    game.early.set(e.pointerId, [e, e]);
    hand('pointerdown', e);
    return;
  }
  pressed = targetAt(e);
  if (pressed) {
    finger = e.pointerId;
    prepare(CARDS.find((c) => c.id === pressed));
    screen.render();
  }
});

canvas.addEventListener('pointermove', early);

canvas.addEventListener('pointerup', (e) => {
  e.preventDefault();
  if (early(e)) return;
  if (pressed && e.pointerId !== finger) return;
  const hit = targetAt(e);
  const was = pressed;
  pressed = null;
  if (hit && hit === was && game && !game.shown) show();
  else if (game && !game.shown) discard();
  screen.render();
});

/** @param {PointerEvent} [e] */
const release = (e) => {
  if (pressed && (!e || e.pointerId === finger)) {
    pressed = null;
    if (game && !game.shown) discard();
    screen.render();
  }
};
canvas.addEventListener('pointercancel', (e) => { if (!early(e)) release(e); });
canvas.addEventListener('pointerleave', release);
addEventListener('pageshow', () => { release(); screen.render(); });
// The loop: it draws, and asks for frames, only while the hub is what is shown (not hidden, no game open) and motion is allowed.
const born = performance.now();
let lastFrame = 0;
// The engine's own `fps` would let a frame come 2 ms early, so the hub would draw more of them: the rule stays here.
function tick(now) {
  if (document.hidden || now - lastFrame < 1000 / LIFE.fps) return;
  lastFrame = now;
  tm = Math.max(0, now - born) / 1000; // a first frame's time can be earlier than born
  screen.render();
}
const loop = stage(canvas, { draw: (_, now) => tick(now) });
function wake() {
  if (still.matches || (game && game.shown)) loop.drop();
  else loop.start();
}
wake();
still.addEventListener('change', () => { tm = 0; wake(); screen.render(); });
document.addEventListener('visibilitychange', () => { if (document.hidden) release(); else screen.render(); });
