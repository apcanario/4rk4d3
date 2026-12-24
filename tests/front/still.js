// Runs in each page before the app: the hub, and a game in the hub's frame. It holds time and chance, and writes down what the app does.
// The app is not changed: the clock, the frames, Math.random, the vibration and the canvas are replaced under it.
// Time moves only in __still.run(ms). The hub and the game in its frame share one clock, one screen and one log.
// The idea is from apcanario/esc test/front/still.js, commit 070c8f4; this file is rlx's own.
(() => {
  const real = window.requestAnimationFrame.bind(window), RealDate = Date;
  let hub = null;
  try { hub = window.top !== window && window.top.__still; } catch { hub = null; }
  const S = hub || shared();
  window.__still = S;

  function shared() {
    const root = window, queue = new Map(), log = [];
    let t = 0, ids = 0, hz = 60, frame = 0;
    const at = (k) => Math.round((k * 10000) / hz) / 10; // as Chrome gives it: to 0.1 ms
    const live = (w) => w === root || w.top === root; // a frame that was taken off the page gets nothing more
    const s = {
      now: () => t, log, asked: 0, hidden: false, before: null, fail: false,
      say: (what) => log.push([t, 'say', what]),
      frames: () => new Promise((done) => real(() => real(done))), // two real frames: an input or a new size has arrived
      rate(n) { hz = n; frame = Math.floor((t * n) / 1000); while (at(frame) <= t) frame++; },
      add(w, fn, when, every, args, isFrame) { queue.set(++ids, { w, fn, at: when, every, args, isFrame }); return ids; },
      drop: (id) => { queue.delete(id); },
      waiting: () => [...queue.values()].filter((q) => q.isFrame && live(q.w)).length,
      async run(ms) {
        const end = t + ms;
        for (;;) {
          while (at(frame) <= t) frame++;
          let first = null;
          for (const [id, q] of queue) {
            if (!live(q.w)) queue.delete(id);
            else if (!q.isFrame && q.at <= end && (!first || q.at < first[1].at)) first = [id, q];
          }
          const next = at(frame);
          if (first && first[1].at <= next) {
            const [id, q] = first;
            t = Math.max(t, q.at);
            if (q.every) q.at = t + q.every; else queue.delete(id);
            call(q, q.args);
          } else if (next <= end) {
            t = next;
            if (!s.hidden) {
              if (s.before) s.before();
              const all = [...queue].filter(([, q]) => q.isFrame);
              for (const [id] of all) queue.delete(id);
              for (const [, q] of all) if (live(q.w)) call(q, [t]);
            }
          } else break;
          await null;
          await null;
        }
        t = end;
      },
      hide(on) { // another app is in front: no frames, and each page is told
        s.hidden = on;
        s.say(on ? 'the page is hidden' : 'the page is back');
        const all = [root, ...[...root.document.querySelectorAll('iframe')].map((f) => f.contentWindow)];
        for (const w of all) w.document.dispatchEvent(new w.Event('visibilitychange', { bubbles: true }));
      },
      pixels(w = root) { // each pixel of the screen's canvas
        const c = w.document.getElementById('screen'), d = w.__get(c).getImageData(0, 0, c.width, c.height).data, u = new Uint32Array(d.buffer);
        let h = 0x811c9dc5;
        for (let i = 0; i < u.length; i++) h = Math.imul(h ^ u[i], 0x01000193);
        return `${c.width}x${c.height} ${hex(h)}`;
      },
    };
    function call(q, args) { try { q.fn(...args); } catch (e) { log.push([t, 'error', String(e.message)]); } }
    return s;
  }

  // ---- time and chance ----
  const wait = (ms) => Math.max(1, Number(ms) || 0);
  window.requestAnimationFrame = (fn) => { S.asked++; return S.add(window, fn, 0, 0, [], true); };
  window.setTimeout = (fn, ms, ...a) => S.add(window, fn, S.now() + wait(ms), 0, a);
  window.setInterval = (fn, ms, ...a) => S.add(window, fn, S.now() + wait(ms), wait(ms), a);
  window.cancelAnimationFrame = window.clearTimeout = window.clearInterval = S.drop;
  const epoch = RealDate.UTC(2026, 0, 1);
  window.Date = class extends RealDate { constructor(...a) { super(...(a.length ? a : [epoch + S.now()])); } static now() { return epoch + S.now(); } };
  performance.now = () => S.now();
  let seed = window.__seed >>> 0;
  Math.random = () => { // not the generator of the app: Park and Miller
    seed = (seed * 48271) % 2147483647 || 1;
    return seed / 2147483647;
  };
  Object.defineProperty(Document.prototype, 'hidden', { get: () => S.hidden, configurable: true });
  Object.defineProperty(Document.prototype, 'visibilityState', { get: () => (S.hidden ? 'hidden' : 'visible'), configurable: true });

  // A real phone: 1080 pixels are 411.43 CSS pixels, and the browser gives the whole pixels. The emulator does not, so the run says them.
  if (window.__box) {
    const Real = window.ResizeObserver, [W, H] = window.__box, k = () => window.devicePixelRatio;
    window.ResizeObserver = class extends Real { constructor(fn) { super((list) => fn(list.map((e) => ({ target: e.target, contentRect: { width: W / k(), height: H / k() }, devicePixelContentBoxSize: [{ inlineSize: W, blockSize: H }] })))); } };
  }

  // ---- vibration: of the browser, or of the Android app ----
  const who = () => (window === window.top ? 'page' : 'frame');
  const vib = window.__vibration;
  if (vib === 'none') delete Navigator.prototype.vibrate;
  else Object.defineProperty(Navigator.prototype, 'vibrate', { configurable: true, value(p) {
    S.log.push([S.now(), 'vibrate', `${JSON.stringify(p)} ${who()}`]);
    if (vib === 'throws') throw new Error('no vibration');
    return vib !== 'refused';
  } });
  if (vib === 'app' && window === window.top) window.Capacitor = { isNativePlatform: () => true, getPlatform: () => 'android',
    Plugins: { RlxHaptics: { vibrate: async (o) => { S.log.push([S.now(), 'vibrate', `the app ${JSON.stringify(o)}`]); } } } };

  // ---- the canvas: each call and each property goes on to the real one, and into a sum for each canvas ----
  const hex = (h) => (h >>> 0).toString(16).padStart(8, '0');
  const G = CanvasRenderingContext2D.prototype, sums = new Map();
  let task = 0, open = false;
  const mix = (h, v) => {
    if (typeof v === 'number') return Math.imul(h ^ Math.round(v * 1e4), 0x01000193);
    if (v instanceof HTMLCanvasElement) return Math.imul(h ^ (sums.get(v)?.h ?? 0) ^ (v.width * 65536 + v.height), 0x01000193);
    const w = String(v);
    for (let i = 0; i < w.length; i++) h = Math.imul(h ^ w.charCodeAt(i), 0x01000193);
    return h;
  };
  const state = () => {
    const g = window.__bricks || window.__pool;
    if (g) { const { config, ...now } = g.snapshot(); return now; } // the fixed values of the game show in what it does
    const c = document.getElementById('screen');
    return { ...c.dataset, game: document.body.dataset.game ?? null, frames: [...document.querySelectorAll('iframe')].map((f) => [f.getAttribute('src'), f.title, f.className]) };
  };
  window.__state = state;
  const shut = () => { // one task is one line: all that it drew, and what the game is then
    open = false;
    const c = document.getElementById('screen'), sum = sums.get(c);
    if (!sum || sum.task !== task) return;
    S.log.push([S.now(), 'draw', `${who()} ${c.width}x${c.height} ${sum.n} ${hex(sum.h)}`, JSON.stringify(state())]);
  };
  const mark = (c, k, a) => {
    if (!open) { open = true; task++; queueMicrotask(shut); }
    let s = sums.get(c);
    if (!s || s.task !== task) sums.set(c, (s = { task, n: 0, h: 0x811c9dc5 }));
    if (k === 'drawImage') s.n++;
    s.h = a.reduce(mix, mix(s.h, k));
  };
  window.__get = (c) => HTMLCanvasElement.prototype.getContext.call(c, '2d');
  for (const [k, d] of Object.entries(Object.getOwnPropertyDescriptors(G))) {
    if (d.set) Object.defineProperty(G, k, { ...d, set(v) { mark(this.canvas, k, [v]); d.set.call(this, v); } });
    else if (typeof d.value === 'function' && !['constructor', 'getImageData'].includes(k)) G[k] = function (...a) { if (S.fail && k === 'fillRect') { S.fail = false; throw new Error('one bad frame'); } mark(this.canvas, k, a); return d.value.apply(this, a); };
  }
  addEventListener('error', (e) => S.log.push([S.now(), 'error', e.message]));
  addEventListener('unhandledrejection', (e) => S.log.push([S.now(), 'error', String(e.reason)]));
})();
