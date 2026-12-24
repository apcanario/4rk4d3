// Serves the app and opens it on a phone, with time and chance held (still.js). For npm run front alone.
// The way of work is from apcanario/esc test/front/app.mjs, commit 070c8f4.
import { createServer } from 'node:http';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

export const HERE = dirname(fileURLToPath(import.meta.url));
export const ROOT = resolve(HERE, '../..');
const STILL = readFileSync(join(HERE, 'still.js'), 'utf8');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
export const sha = (x) => createHash('sha256').update(x).digest('hex').slice(0, 10);

/** The screens. The first three are the ones of each game: whole pixels at three scales; big is 1081.5 pixels wide, as a real phone can be. */
export const SCREENS = {
  small: [360, 640, 2], big: [412, 915, 2.625], land: [800, 360, 2.625],
  phone: [411, 914, 2.625], tiny: [120, 200, 1], wide: [1600, 900, 1], tall: [360, 800, 3],
};

/** from: a folder, or 'git:<commit>'. plant: { file: (text) => text }, a change that is not on the disk. Only what sw.js FILES names is served. */
export async function serve(from = ROOT, plant = {}) {
  const kept = new Map();
  const read = (file) => {
    if (!kept.has(file)) {
      let body = from.startsWith('git:')
        ? execFileSync('git', ['show', `${from.slice(4)}:${file}`], { cwd: ROOT, stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26 })
        : readFileSync(join(from, file));
      if (plant[file]) {
        const text = body.toString(), next = plant[file](text);
        if (next === text) throw new Error(`the plant in ${file} changes nothing`);
        body = Buffer.from(next);
      }
      kept.set(file, body);
    }
    return kept.get(file);
  };
  const sw = read('sw.js').toString();
  const shipped = new Set([...sw.slice(sw.indexOf('const FILES'), sw.indexOf('];')).matchAll(/'\.\/([^']*)'/g)].map((m) => m[1]));
  shipped.add('sw.js');
  for (const file of Object.keys(plant)) read(file);
  let cut = false;
  const server = createServer((req, res) => {
    if (cut) { req.socket.destroy(); return; }
    const path = decodeURIComponent(new URL(req.url, 'http://x').pathname), file = path.startsWith('/4rk4d3/') ? path.slice(8) : null;
    try {
      if (file === null || !shipped.has(file)) throw new Error('not shipped');
      const name = file === '' || file.endsWith('/') ? `${file}index.html` : file, body = read(name);
      res.writeHead(200, { 'content-type': TYPES[extname(name)] ?? 'application/octet-stream', 'cache-control': 'no-cache' });
      res.end(body);
    } catch { res.writeHead(path === '/favicon.ico' ? 204 : 404); res.end(); }
  });
  await new Promise((done) => server.listen(0, '127.0.0.1', done));
  return { url: `http://127.0.0.1:${server.address().port}/4rk4d3/`, cut(on) { cut = on; if (on) server.closeAllConnections(); }, close: () => { server.closeAllConnections(); server.close(); } };
}

const ARGS = ['--disable-gpu', '--num-raster-threads=1', '--disable-partial-raster'];
export const browser = () => chromium.launch({ args: ARGS }).catch((e) => {
  if (!/Executable doesn't exist/.test(e.message)) throw e;
  execFileSync(process.execPath, [join(dirname(createRequire(import.meta.url).resolve('playwright-core/package.json')), 'cli.js'), 'install', '--only-shell', 'chromium'], { stdio: 'inherit' });
  return chromium.launch({ args: ARGS });
});

const short = (s) => {
  if (s.balls) return `cue ${s.balls[0].x.toFixed(2)},${s.balls[0].y.toFixed(2)} ${s.balls.filter((b) => !b.potted).length} balls${s.moving ? ' moving' : ''}${s.aiming ? ' aiming' : ''}`;
  if (s.game && s.game.rows) return `${s.mode} ${s.count} bricks paddle ${s.game.paddleX.toFixed(2)} ball ${s.game.ball ? `${s.game.ball.x.toFixed(2)},${s.game.ball.y.toFixed(2)}` : 'none'} pace ${s.game.pace.toFixed(1)} step ${s.step}`;
  return `hub tm ${s.tm} step ${s.scene}${s.game ? ` shows ${s.game}` : ''}`;
};

/** Waits in Node: the timers of the page stand still. */
async function until(page, ready) {
  for (let i = 0; i < 1000; i++) { if (await page.evaluate(ready).catch(() => false)) return; await new Promise((done) => setTimeout(done, 15)); }
  throw new Error('the page did not get ready');
}

/** One run: a page of the app, and the lines of what it did. */
export async function open(b, url, { page: path = '', screen = 'small', seed = 1, dark = false, still = false, vibration = 'browser', hz = 60, box = null, group: span = 250 } = {}) {
  const [width, height, deviceScaleFactor] = SCREENS[screen], out = [];
  const context = await b.newContext({ viewport: { width, height }, deviceScaleFactor, isMobile: true, hasTouch: true, serviceWorkers: 'block',
    colorScheme: dark ? 'dark' : 'light', reducedMotion: still ? 'reduce' : 'no-preference' });
  const page = await context.newPage(), cdp = await context.newCDPSession(page), fingers = new Map();
  await page.addInitScript(`window.__seed = ${seed}; window.__vibration = '${vibration}'; window.__box = ${JSON.stringify(box)};`);
  await page.addInitScript(STILL);
  const stamp = (t) => t.toFixed(1).padStart(8);
  /** The log since the last call: the pictures of each quarter of a second are one line, with a sum of when, what and in which state. */
  const flush = async () => {
    const log = await page.evaluate(() => window.__still.log.splice(0));
    let group = null;
    const end = () => { if (group) out.push(`${stamp(group.t)} ${group.who} ${group.n} pictures ${group.size} ${sha(group.all.join('|'))} ${short(JSON.parse(group.state))}`); group = null; };
    for (const [t, kind, what, state] of log) {
      if (kind !== 'draw') { end(); out.push(`${stamp(t)} ${kind} ${what}`); continue; }
      const [who, size] = what.split(' '), slot = Math.floor(t / span);
      if (!group || group.slot !== slot || group.who !== who || group.size !== size) { end(); group = { slot, who, size, n: 0, all: [] }; }
      Object.assign(group, { t, state, n: group.n + 1 });
      group.all.push(`${t} ${what} ${sha(state)}`);
    }
    end();
  };
  const arrived = async () => { await page.evaluate(() => window.__still.frames()); await flush(); };
  // touchStart and touchMove name each finger that is down; touchEnd names the one that lifts
  const touch = async (type, points = [...fingers]) => { await cdp.send('Input.dispatchTouchEvent', { type, touchPoints: points.map(([id, [x, y]]) => ({ id, x, y })) }); await arrived(); };
  const xy = (x, y) => [x * r.width, y * r.height];
  const r = {
    page, cdp, out, width, height,
    say: (text) => out.push(`-- ${text}`),
    run: async (ms) => { await page.evaluate((n) => window.__still.run(n), ms); await flush(); },
    // a finger, by its place as a share of the screen. The browser makes the pointer events
    down: async (x, y, id = 0) => { out.push(`-- finger ${id} down ${x} ${y}`); fingers.set(id, xy(x, y)); await touch('touchStart'); },
    move: async (x, y, id = 0) => { out.push(`-- finger ${id} to ${x} ${y}`); fingers.set(id, xy(x, y)); await touch('touchMove'); },
    up: async (id = 0) => { out.push(`-- finger ${id} up`); const gone = fingers.get(id); fingers.delete(id); await touch('touchEnd', fingers.size ? [[id, gone]] : []); },
    cancel: async () => { out.push('-- the system takes the finger'); fingers.clear(); await touch('touchCancel', []); },
    card: async (id) => { const h = JSON.parse(await page.evaluate(() => document.getElementById('screen').dataset.hits))[id]; return [h.x / r.width, h.y / r.height]; },
    /** The game that is in the hub's frame has loaded and has drawn. */
    loaded: async () => { await until(page, () => { const f = document.querySelector('iframe'), w = f && f.contentWindow, g = w && (w.__bricks || w.__pool); return !!g && w.document.readyState === 'complete' && w.document.getElementById('screen').width !== 300; }); await arrived(); },
    back: async () => { out.push('-- back'); await page.evaluate(() => new Promise((done) => { addEventListener('popstate', () => done(), { once: true }); history.back(); })); await arrived(); },
    size: async (w, h) => { out.push(`-- the screen is ${w} x ${h}`); r.width = w; r.height = h; await page.setViewportSize({ width: w, height: h }); await until(page, `innerWidth === ${w} && innerHeight === ${h}`); await arrived(); await arrived(); },
    theme: async (name) => { out.push(`-- the phone is ${name}`); await page.emulateMedia({ colorScheme: name }); await arrived(); },
    motion: async (v) => { out.push(`-- motion: ${v}`); await page.emulateMedia({ reducedMotion: v }); await arrived(); },
    hide: async (on) => { await page.evaluate((o) => window.__still.hide(o), on); await arrived(); },
    fire: async (type) => { out.push(`-- ${type}`); await page.evaluate((k) => { for (const w of [window, ...[...document.querySelectorAll('iframe')].map((f) => f.contentWindow)]) w.dispatchEvent(new w.PageTransitionEvent(k, { persisted: true })); }, type); await arrived(); },
    rate: async (n) => { out.push(`-- a screen of ${n} Hz`); await page.evaluate((k) => window.__still.rate(k), n); },
    /** The next call to the canvas throws, one time. */
    fail: async () => { out.push('-- one frame has an error'); await page.evaluate(() => { window.__still.fail = true; }); },
    /** What the canvas holds now, each pixel; and the game's in the hub's frame. */
    pic: async (name = '') => { out.push(`   pixels ${name ? `${name} ` : ''}${await page.evaluate(() => [window, ...[...document.querySelectorAll('iframe')].map((f) => f.contentWindow)].map((w) => window.__still.pixels(w)).join(' and '))}`); },
    /** The whole page as a person sees it. */
    photo: async (name) => { out.push(`   photo ${name} ${await photo(page)}`); },
    /** How many frames the page asks for in a second when nothing should move. */
    quiet: async () => { const n = await page.evaluate(() => { const a = window.__still.asked; return window.__still.run(1000).then(() => window.__still.asked - a); }); await flush(); out.push(`   frames asked for in one second: ${n}`); },
    bot: (kind, ms) => bot(page, kind, ms).then(flush),
    reload: async () => { out.push('-- reload'); await flush(); await page.reload({ waitUntil: 'load' }); await until(page, () => !history.state); await ready(); },
    close: async () => { await flush(); await context.close(); },
  };
  const ready = async () => { await until(page, () => { const c = document.getElementById('screen'); return !!c && c.width !== 300 && !!window.__still && (!!window.__bricks || !!window.__pool || window.__still.waiting() > 0 || !!c.dataset.hits); }); await arrived(); };
  await page.goto(url + path, { waitUntil: 'load' });
  await ready();
  if (hz !== 60) await r.rate(hz);
  return r;
}

/** The pixels of the page in the browser's own PNG, read back by the browser: no other library is needed. */
async function photo(page) {
  const png = await page.screenshot({ animations: 'allow' });
  const helper = await page.context().newPage();
  try {
    await helper.goto('about:blank');
    const list = await helper.evaluate(async (b64) => { const i = new Image(); i.src = `data:image/png;base64,${b64}`; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height;
      const g = HTMLCanvasElement.prototype.getContext.call(c, '2d'); g.drawImage(i, 0, 0); const d = new Uint32Array(g.getImageData(0, 0, c.width, c.height).data.buffer); let h = 0x811c9dc5; for (let k = 0; k < d.length; k++) h = Math.imul(h ^ d[k], 0x01000193); return `${c.width}x${c.height} ${(h >>> 0).toString(16)}`; }, png.toString('base64'));
    return list;
  } finally { await helper.close(); }
}

/** A player that moves before each frame, for a long run. It reads the hook of the game and sends pointer events as a finger does. */
async function bot(page, kind, ms) {
  await page.evaluate(async ([k, n]) => {
    const S = window.__still, f = document.querySelector('iframe'), w = f ? f.contentWindow : window, c = w.document.getElementById('screen');
    const send = (type, x, y) => c.dispatchEvent(new w.PointerEvent(type, { pointerId: 9, clientX: x, clientY: y, bubbles: true, cancelable: true }));
    const mid = [c.clientWidth / 2, c.clientHeight * 0.6];
    let i = 0;
    if (k === 'bricks') {
      let x = mid[0];
      send('pointerdown', ...mid);
      S.before = () => {
        i++;
        const v = w.__bricks.live(), s = w.__bricks.snapshot();
        if (!v.ball || Math.floor(i / 900) % 4 === 3) return; // now and then it lets the ball fall
        const want = v.ball.x + 2.5 - 15 + 12 * Math.sin(i / 23), dx = Math.max(-6, Math.min(6, want - v.paddleX));
        x += (dx / s.sensitivity) * s.view.scale * (c.clientWidth / c.width);
        send('pointermove', x, mid[1]);
      };
      await S.run(n);
      S.before = null;
      send('pointerup', x, mid[1]);
    } else {
      let step = -1, a = 0, shot = 0;
      S.before = () => {
        const s = w.__pool.snapshot();
        if (step < 0 && (s.moving || s.balls[0].potted || s.rackAt >= 0)) return;
        step++;
        if (step === 0) { a = 1.35 + shot * 2.399; if (!shot) a = 1.62; shot++; send('pointerdown', ...mid); return; }
        const css = (s.geo.scale * c.clientWidth) / c.width, len = Math.min(1, step / 6) * (shot % 5 === 4 ? 12 : 26) * css;
        const at = [mid[0] + Math.cos(a) * len, mid[1] + Math.sin(a) * len];
        if (step < 9) send('pointermove', ...at);
        else { send('pointerup', ...at); step = -1; }
      };
      await S.run(n);
      S.before = null;
      send('pointercancel', ...mid);
    }
  }, [kind, ms]);
}

export async function pool(jobs, n, work) { // n at a time; the order of the results is that of the jobs
  const out = [];
  let i = 0;
  await Promise.all(Array.from({ length: n }, async () => { while (i < jobs.length) { const k = i++; out[k] = await work(jobs[k]); } }));
  return out;
}
