// The app as the Play review meets it, for a real ten minutes (npm run play:walk; not a part of tests/all.sh, for it is slow).
// The files are those that tools/build-www.mjs puts in the Android app, the bridge of the app is a stand-in, and there is NO network from the first
// start: each file comes from the disk, and any other request is a failure. Real time, real touches, a finger that plays.
// It proves nothing about the APK, the WebView of a phone or Android itself.   --minutes N (default 10)
import { mkdtempSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { extname, join } from 'node:path';
import { browser, ROOT } from './front/app.mjs';

const at = process.argv.indexOf('--minutes'), MINUTES = at < 0 ? 10 : Number(process.argv[at + 1]);
if (!(MINUTES > 0)) throw new Error('--minutes takes a number above 0');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const www = mkdtempSync(join(tmpdir(), 'rlx-www-')), wait = (ms) => new Promise((done) => setTimeout(done, ms));
execFileSync(process.execPath, [join(ROOT, 'tools/build-www.mjs'), www]);
const bad = [], b = await browser(), ORIGIN = 'https://localhost';
const said = (ok, what) => { console.log(`${ok ? 'PASS' : 'FAIL'} ${what}`); if (!ok) bad.push(what); };

/** One phone or tablet, with no network. */
async function phone([width, height, ratio], { dark = false, text = 100 } = {}) {
  const context = await b.newContext({ viewport: { width, height }, deviceScaleFactor: ratio, isMobile: true, hasTouch: true, serviceWorkers: 'block', colorScheme: dark ? 'dark' : 'light' });
  const seen = { errors: [], asked: 0, strange: [], kept: [], shakes: { hub: 0, bricks: 0, pool: 0 } };
  await context.setOffline(true);
  await context.route('**/*', (route) => {
    const url = new URL(route.request().url());
    let file = decodeURIComponent(url.pathname).slice(1);
    if (file === '' || file.endsWith('/')) file += 'index.html';
    seen.asked++;
    if (url.origin !== ORIGIN || !existsSync(join(www, file))) { if (file !== 'favicon.ico') seen.strange.push(url.href); return route.abort(); }
    return route.fulfill({ contentType: TYPES[extname(file)] ?? 'application/octet-stream', body: readFileSync(join(www, file)) });
  });
  await context.exposeFunction('__shake', (id) => { seen.shakes[id]++; });
  await context.addInitScript((size) => {
    /** @type {any} */ (window).Capacitor = { isNativePlatform: () => true, Plugins: { RlxHaptics: { vibrate: async () => /** @type {any} */ (window).__shake(document.body.dataset.game ?? 'hub') } } };
    for (const name of ['fillText', 'strokeText']) CanvasRenderingContext2D.prototype[name] = () => { throw new Error('text on the canvas'); };
    if (size !== 100) addEventListener('DOMContentLoaded', () => { document.documentElement.style.fontSize = `${size}%`; });
  }, text);
  const page = await context.newPage(), cdp = await context.newCDPSession(page);
  page.on('pageerror', (e) => seen.errors.push(e.message));
  page.on('crash', () => seen.errors.push('the page crashed'));
  page.on('console', (m) => { if (m.type() === 'error') seen.errors.push(m.text()); });
  const touch = (type, ...p) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: p.length ? [{ x: p[0], y: p[1] }] : [] });
  await page.goto(`${ORIGIN}/`);
  await page.waitForFunction(() => !!document.getElementById('screen').dataset.hits);
  const open = async (id) => {
    const h = JSON.parse(await page.evaluate(() => document.getElementById('screen').dataset.hits))[id];
    await touch('touchStart', h.x, h.y); await wait(60); await touch('touchEnd');
    await page.waitForFunction(() => { const w = /** @type {any} */ (document.querySelector('iframe.shown'))?.contentWindow; return !!w && !!(w.__bricks || w.__pool) && w.document.getElementById('screen').width !== 300; }, null, { timeout: 10000 });
  };
  /** Leaves the game. What it stored is read before that: the next page that opens would take an rlx key away (clearStored). */
  const back = async () => { const n = await stored(); if (n) seen.kept.push(n); await page.evaluate(() => history.back()); await page.waitForFunction(() => !document.querySelector('iframe'), null, { timeout: 10000 }); };
  const stored = () => page.evaluate(async () => localStorage.length + sessionStorage.length + document.cookie.length + (await indexedDB.databases()).length + (await caches.keys()).length);
  /** What the screen shows is the game alone: the canvas fills it, there is no text, nothing to scroll. */
  const whole = () => page.evaluate(() => [window, ...[...document.querySelectorAll('iframe')].map((f) => f.contentWindow)].every((w) => {
    const d = w.document, r = d.getElementById('screen').getBoundingClientRect();
    return !d.body.innerText.trim() && r.left <= 0 && r.top <= 0 && r.right >= innerWidth && r.bottom >= innerHeight && d.documentElement.scrollHeight <= innerHeight && d.documentElement.scrollWidth <= innerWidth;
  }));
  return { page, seen, touch, open, back, stored, whole, close: () => context.close() };
}

try {
  // ---- short visits: each size, light and dark, turned, with the largest text of the system ----
  const SIZES = { 'a small phone': [320, 533, 1.5], 'a phone of 1080 pixels': [411, 914, 2.625], 'a tall phone': [360, 800, 3], 'a tablet upright': [800, 1280, 2], 'a foldable, open': [673, 841, 2.625], 'a tablet on its side': [1280, 800, 2] };
  for (const [name, size] of Object.entries(SIZES)) for (const dark of [false, true]) {
    const p = await phone(size, { dark, text: dark ? 200 : 100 });
    let ok = await p.whole();
    for (const id of ['bricks', 'pool']) {
      await p.open(id); await wait(150); ok = ok && await p.whole();
      await p.page.setViewportSize({ width: size[1], height: size[0] }); await wait(250); ok = ok && await p.whole();
      await p.page.setViewportSize({ width: size[0], height: size[1] }); await wait(250); ok = ok && await p.whole();
      await p.back();
    }
    said(ok && !p.seen.errors.length && !p.seen.strange.length && !p.seen.kept.length && !(await p.stored()), `${name}, ${dark ? 'dark, text at 200 percent' : 'light'}: no network, both games open, turn and close; the screen is full, no text ${p.seen.errors.concat(p.seen.strange, p.seen.kept)}`);
    await p.close();
  }

  // ---- the long play ----
  const p = await phone([411, 914, 2.625]), t0 = Date.now(), end = t0 + MINUTES * 60000, cdp = await p.page.context().newCDPSession(p.page), heap = async () => { await cdp.send('HeapProfiler.collectGarbage'); return Math.round((await cdp.send('Runtime.getHeapUsage')).usedSize / 1e5) / 10; }
  const first = await heap(), did = { games: 0, strokes: 0, popped: 0, shots: 0, rolled: 0, away: 0, themes: 0, turns: 0 };
  for (let round = 0; Date.now() < end; round++) {
    const id = round % 2 ? 'pool' : 'bricks', until = Math.min(end, Date.now() + 25000);
    await p.open(id); did.games++;
    while (Date.now() < until) {
      if (id === 'bricks') { // the finger follows the ball
        const before = await p.page.evaluate(() => /** @type {any} */ (document.querySelector('iframe')).contentWindow.__bricks.snapshot().count);
        await p.touch('touchStart', 205, 700); did.strokes++;
        let x = 205;
        for (let i = 0; i < 120 && Date.now() < until; i++) {
          const d = await p.page.evaluate(() => { const w = /** @type {any} */ (document.querySelector('iframe')).contentWindow, v = w.__bricks.live(); return v.ball ? v.ball.x - 12 - v.paddleX : 0; });
          x = Math.max(30, Math.min(380, x + Math.max(-12, Math.min(12, d))));
          await p.touch('touchMove', x, 700); await wait(16);
        }
        await p.touch('touchEnd'); await wait(120);
        if (before !== await p.page.evaluate(() => /** @type {any} */ (document.querySelector('iframe')).contentWindow.__bricks.snapshot().count)) did.popped++;
      } else {
        const a = did.shots * 2.399;
        await p.touch('touchStart', 205, 550);
        for (let i = 1; i <= 6; i++) { await p.touch('touchMove', 205 + Math.cos(a) * 12 * i, 550 + Math.sin(a) * 12 * i); await wait(16); }
        await p.touch('touchEnd'); did.shots++; await wait(100);
        if (await p.page.evaluate(() => /** @type {any} */ (document.querySelector('iframe')).contentWindow.__pool.snapshot().moving)) did.rolled++;
        await wait(2400);
      }
    }
    if (round % 3 === 1) { await p.page.emulateMedia({ colorScheme: round % 2 ? 'dark' : 'light' }); did.themes++; }
    if (round % 4 === 2) { await p.page.setViewportSize({ width: 914, height: 411 }); await wait(400); await p.page.setViewportSize({ width: 411, height: 914 }); await wait(400); did.turns++; }
    if (round % 5 === 3) { // another app in front
      for (const s of ['hidden', 'visible']) { await p.page.evaluate((v) => { for (const w of [window, ...[...document.querySelectorAll('iframe')].map((f) => f.contentWindow)]) { Object.defineProperty(w.document, 'hidden', { value: v === 'hidden', configurable: true }); Object.defineProperty(w.document, 'visibilityState', { value: v, configurable: true }); w.document.dispatchEvent(new w.Event('visibilitychange', { bubbles: true })); } }, s); await wait(600); }
      did.away++;
    }
    await p.back(); await wait(500);
  }
  const last = await heap(), minutes = ((Date.now() - t0) / 60000).toFixed(1);
  said(!p.seen.errors.length, `${minutes} minutes of play with no error and no crash ${JSON.stringify(did)} ${p.seen.errors.slice(0, 5)}`);
  said(!p.seen.strange.length, `${p.seen.asked} requests, each one a file of the app ${p.seen.strange.slice(0, 5)}`);
  said(did.popped > did.strokes / 2 && did.rolled > did.shots / 2, `the games were played: bricks went in ${did.popped} of ${did.strokes} strokes, balls rolled after ${did.rolled} of ${did.shots} pulls`);
  said(!p.seen.kept.length && !(await p.stored()), 'nothing is stored, looked at before each way back: no storage, cookie, database or cache');
  said(p.seen.shakes.bricks > 0 && p.seen.shakes.pool > 0, `${JSON.stringify(p.seen.shakes)} vibrations went to the app's own plugin`);
  said(last < first + 5, `memory: ${first} MB at the start, ${last} MB at the end`);
  said(await p.whole() && await p.page.evaluate(() => !document.querySelector('iframe')), 'at the end the hub is there, whole');
} finally { await b.close(); rmSync(www, { recursive: true, force: true }); }
console.log(bad.length ? `play-walk FAILED: ${bad.length}` : 'play-walk ok');
process.exitCode = bad.length ? 1 : 0;
