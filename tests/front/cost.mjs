// What a frame costs in script, before and now, with the processor six times slower: node tests/front/cost.mjs [commit]. Not a part of the check.
// The same 120 frames of the same game are drawn one after the other, with no wait, so that the browser's own pauses do not count. Old and new take turns.
import { browser, ROOT, serve } from './app.mjs';

const from = process.argv[2] ?? 'origin/main', b = await browser(), apps = [['before', await serve(`git:${from}`)], ['now', await serve(ROOT)]], got = {};
const PUMP = `(() => { let t = 0, all = []; const pn = performance.now.bind(performance); performance.now = () => t; Math.random = () => 0.37;
  window.requestAnimationFrame = (fn) => all.push(fn); window.cancelAnimationFrame = (id) => { all[id - 1] = null; };
  window.__pump = (n) => { const a = pn(); let k = 0; for (let i = 0; i < n; i++) { t += 1000 / 60; const now = all; all = []; for (const fn of now) if (fn) { fn(t); k++; } } return [pn() - a, k]; }; })();`;
async function one(s, kind) {
  const c = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true, serviceWorkers: 'block' }), p = await c.newPage(), cdp = await c.newCDPSession(p);
  await p.addInitScript(PUMP);
  await p.goto(s.url + { hub: '', bricks: 'games/bricks/index.html', pool: 'games/pool/index.html' }[kind], { waitUntil: 'load' });
  for (let i = 0; i < 200 && !(await p.evaluate(() => document.getElementById('screen').width !== 300)); i++) await new Promise((r) => setTimeout(r, 15));
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 6 });
  const res = await p.evaluate((k) => {
    const c = document.getElementById('screen'), send = (type, y) => c.dispatchEvent(new PointerEvent(type, { pointerId: 9, clientX: 200, clientY: y, bubbles: true }));
    if (k === 'bricks') { send('pointerdown', 600); window.__pump(20); }
    if (k === 'pool') { send('pointerdown', 600); send('pointermove', 720); window.__pump(2); send('pointerup', 720); }
    window.__pump(30); // warm
    return window.__pump(120);
  }, kind);
  await c.close();
  return res;
}
for (let i = 0; i < 6; i++) for (const kind of ['hub', 'bricks', 'pool']) for (const [name, s] of i % 2 ? [...apps].reverse() : apps) (got[`${kind} ${name}`] ??= []).push(await one(s, kind));
for (const [k, l] of Object.entries(got)) { const v = l.map(([ms, n]) => ms / n).sort((x, y) => x - y); console.log(`${k.padEnd(14)} ${l[0][1]} calls, middle ${((v[2] + v[3]) / 2).toFixed(2)} ms, from ${v[0].toFixed(2)} to ${v[5].toFixed(2)}`); }
await b.close();
for (const [, s] of apps) s.close();
