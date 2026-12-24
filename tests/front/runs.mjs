// The runs of npm run front. Each one opens the app with a fixed seed on a held clock, does what a person does, and gives the lines of what the app did.
const BRICKS = 'games/bricks/index.html', POOL = 'games/pool/index.html';

const RUNS = {};
const add = (name, how, go) => { RUNS[name] = { how, go }; };
const pictures = async (r, n, ms) => { for (let i = 0; i < n; i++) { await r.run(ms); await r.pic(); } };
const drag = async (r, points, id = 0) => { for (const [x, y] of points) { await r.move(x, y, id); await r.run(33); } };
const shoot = async (r, dx, dy, x = 0.5, y = 0.6) => { await r.down(x, y); await r.run(40); await drag(r, [[x + dx / 2, y + dy / 2], [x + dx, y + dy]]); await r.pic('aim'); await r.up(); };
const openCard = async (r, id) => { const [x, y] = await r.card(id); await r.down(x, y); await r.loaded(); await r.run(60); await r.up(); await r.run(100); };

// ---- each page at three sizes ----
for (const [i, screen] of ['small', 'big', 'land'].entries()) {
  add(`hub: ${screen}`, { screen, seed: 10 + i }, async (r) => { await r.pic('first'); await pictures(r, 6, 700); await r.run(9000); await r.pic(); });
  add(`bricks: a played run, ${screen}`, { page: BRICKS, screen, seed: 20 + i }, async (r) => { await r.pic('first'); await r.quiet(); for (let k = 0; k < 8; k++) { await r.bot('bricks', 4000); await r.pic(); await r.run(120); await r.pic('paused'); } await r.quiet(); });
  add(`pool: a played run, ${screen}`, { page: POOL, screen, seed: 30 + i }, async (r) => { await r.pic('first'); await r.quiet(); for (let k = 0; k < 8; k++) { await r.bot('pool', 4500); await r.pic(); } await r.run(12000); await r.quiet(); await r.pic('at rest'); });
}
for (const screen of ['tiny', 'wide', 'tall']) add(`sizes: ${screen}`, { screen, seed: 40 }, async (r) => {
  await r.run(400); await r.pic('hub'); await r.photo('hub'); await openCard(r, 'bricks'); await r.bot('bricks', 1500); await r.pic('bricks'); await r.photo('bricks');
  await r.back(); await openCard(r, 'pool'); await r.bot('pool', 1500); await r.pic('pool'); await r.photo('pool'); await r.back(); await r.pic('hub again');
});

add('sizes: a real phone of 1080 pixels', { screen: 'phone', box: [1080, 2400], seed: 41 }, async (r) => { await r.run(400); await r.pic('hub'); await openCard(r, 'bricks'); await r.bot('bricks', 1500); await r.pic(); await r.back(); await openCard(r, 'pool'); await shoot(r, 0.02, 0.15); await r.run(1000); await r.pic(); await r.back(); });

// ---- the hub ----
add('hub: dark, and the phone changes its colours', { screen: 'small', dark: true, seed: 3 }, async (r) => { await r.run(1200); await r.pic(); await r.theme('light'); await r.run(20); await r.pic(); await r.run(400); await r.theme('dark'); await r.run(300); await r.pic(); });
add('hub: reduced motion, off and on', { still: true, seed: 3 }, async (r) => { await r.pic(); await r.quiet(); await r.theme('dark'); await r.run(100); await r.pic(); await r.motion('no-preference'); await r.run(800); await r.pic(); await r.motion('reduce'); await r.run(500); await r.pic(); });
add('hub: screens of 90, 120, 30, 60.2 and 59.7 Hz', { hz: 90, seed: 3 }, async (r) => { await r.run(2000); await r.rate(120); await r.run(2000); await r.rate(30); await r.run(2000); await r.rate(60.2); await r.run(3000); await r.rate(59.7); await r.run(2000); await r.pic(); });
add('hub: a card is pressed and let go beside it', { screen: 'tall', seed: 4 }, async (r) => {
  const [x, y] = await r.card('bricks'); await r.run(300); await r.down(x, y); await r.loaded(); await r.pic('pressed'); await r.photo('pressed'); await r.run(200);
  await r.move(x, 0.1); await r.run(100); await r.up(); await r.run(200); await r.pic('let go in the sky');
  const [x2, y2] = await r.card('pool'); await r.down(x2, y2); await r.loaded(); await r.run(50); await r.cancel(); await r.run(100); await r.pic('taken by the system');
  await r.down(x, y); await r.loaded(); await r.move(x2, y2); await r.up(); await r.run(100); await r.pic('from one card to the other');
});
add('hub: the edges, the sky, two fingers', { screen: 'small', seed: 5 }, async (r) => {
  const [x, y] = await r.card('bricks'), [x2, y2] = await r.card('pool');
  await r.down(0.02, y); await r.run(60); await r.up(); await r.down(0.98, y2); await r.run(60); await r.up(); await r.down(0.5, 0.05); await r.up(); await r.run(100); await r.pic('nothing opened');
  await r.down(x, y); await r.loaded(); await r.down(x2, y2, 1); await r.loaded(); await r.run(60); await r.up(1); await r.run(60); await r.up(); await r.run(200); await r.pic('two fingers');
});
add('hub: opens a game, back, the other, back', { screen: 'tall', seed: 6 }, async (r) => {
  await r.run(500); await openCard(r, 'bricks'); await r.photo('bricks'); await r.bot('bricks', 2500); await r.run(300); await r.pic(); await r.back(); await r.run(500); await r.pic('hub');
  await openCard(r, 'pool'); await r.photo('pool'); await r.quiet(); await r.bot('pool', 2500); await r.pic(); await r.back(); await r.run(300); await r.photo('hub'); await openCard(r, 'bricks'); await r.run(200); await r.pic('a fresh field'); await r.back(); await r.run(100);
});
add('hub: loaded again while a game is open', { seed: 7 }, async (r) => { await openCard(r, 'pool'); await r.run(200); await r.reload(); await r.run(500); await r.pic(); await openCard(r, 'bricks'); await r.run(200); await r.pic(); await r.back(); await r.run(100); await r.pic(); });
add('hub: behind another app, short and for six minutes', { seed: 8, group: 1000 }, async (r) => {
  await r.run(500); await r.hide(true); await r.run(10000); await r.pic('hidden'); await r.hide(false); await r.pic('back, before a frame'); await r.run(300); await r.pic();
  await openCard(r, 'bricks'); await r.rate(10); await r.bot('bricks', 130000); await r.back(); await r.rate(60); await r.run(100); await r.pic('two steps later');
  await r.hide(true); await r.run(360000); await r.hide(false); await r.run(300); await r.pic('a new sunset');
});
add('hub: the phone is turned', { screen: 'big', seed: 9 }, async (r) => { await r.run(400); await r.size(915, 412); await r.pic('before a frame'); await r.run(300); await r.pic(); await r.size(412, 915); await r.pic('before a frame'); await r.size(412, 700); await r.pic(); await r.run(300); await r.pic(); await r.fire('pageshow'); await r.pic(); });

// ---- Bricks ----
add('bricks: a finger down, along, up, and again', { page: BRICKS, screen: 'big', seed: 50 }, async (r) => {
  await r.down(0.5, 0.7); await r.run(100); await r.pic('resuming'); await drag(r, [[0.55, 0.7], [0.62, 0.72], [0.4, 0.7]]); await r.run(700); await r.pic(); await drag(r, [[0.2, 0.7], [0.1, 0.7], [0.9, 0.5]]); await r.run(1200);
  await r.up(); await r.pic('lifted'); await r.run(500); await r.quiet(); await r.pic('paused'); await r.down(0.5, 0.3); await r.run(100); await r.up(); await r.run(400); await r.down(0.3, 0.3); await r.run(900); await r.pic(); await r.cancel(); await r.quiet(); await r.pic('taken by the system');
});
add('bricks: two fingers, and the edges', { page: BRICKS, seed: 51 }, async (r) => {
  await r.down(0.03, 0.5); await r.run(400); await r.up(); await r.pic('an edge starts nothing'); await r.down(0.3, 0.7); await r.run(400); await r.down(0.7, 0.7, 1); await drag(r, [[0.8, 0.7], [0.9, 0.7]], 1); await drag(r, [[0.4, 0.7]]); await r.up(); await r.run(200); await drag(r, [[0.6, 0.7], [0.5, 0.7]], 1); await r.pic(); await r.up(1); await r.run(200); await r.quiet();
});
add('bricks: behind another app', { page: BRICKS, seed: 52 }, async (r) => {
  await r.down(0.5, 0.7); await r.run(1500); await r.hide(true); await r.run(3000); await r.pic('hidden'); await r.hide(false); await r.pic('back, before a frame'); await r.run(500); await r.quiet(); await r.move(0.6, 0.7); await r.run(100); await r.up(); await r.run(100); await r.down(0.5, 0.7); await r.run(100); await r.hide(true); await r.hide(false); await r.run(800); await r.pic(); await r.up();
  await r.down(0.4, 0.7); await r.run(800); await r.fire('pagehide'); await r.quiet(); await r.fire('pageshow'); await r.run(200); await r.pic(); await r.quiet(); await r.up(); await r.run(100);
});
add('bricks: the phone is turned while the ball flies', { page: BRICKS, screen: 'big', seed: 53 }, async (r) => { await r.down(0.5, 0.7); await r.run(1500); await r.size(915, 412); await r.pic('before a frame'); await r.run(300); await r.pic(); await r.size(412, 915); await r.pic('before a frame'); await r.run(700); await r.pic(); await r.up(); await r.run(100); await r.size(500, 800); await r.pic('paused, before a frame'); await r.quiet(); await r.pic(); });
add('bricks: the phone changes its colours; reduced motion', { page: BRICKS, seed: 54 }, async (r) => { await r.bot('bricks', 2500); await r.theme('dark'); await r.run(100); await r.pic('dark'); await r.bot('bricks', 2000); await r.pic(); await r.motion('reduce'); await r.bot('bricks', 2500); await r.pic('still'); await r.theme('light'); await r.quiet(); await r.pic(); });
add('bricks: screens of 90, 120 and 30 Hz', { page: BRICKS, seed: 55, hz: 90 }, async (r) => { await r.bot('bricks', 1500); await r.rate(120); await r.bot('bricks', 1500); await r.rate(30); await r.bot('bricks', 1500); await r.pic(); });
add('bricks: from sunset to dusk and slower', { page: BRICKS, seed: 56, hz: 10, group: 5000 }, async (r) => { for (let i = 0; i < 13; i++) { await r.bot('bricks', 60000); await r.pic(`minute ${i + 1}`); } await r.hide(true); await r.run(301000); await r.hide(false); await r.bot('bricks', 3000); await r.pic('the clock begins again'); });
add('bricks: misses', { page: BRICKS, seed: 57 }, async (r) => { await r.down(0.5, 0.7); await drag(r, [[0.3, 0.7], [0.05, 0.7], [0.01, 0.7]]); for (let i = 0; i < 12; i++) { await r.run(700); await r.pic(); } await r.up(); });

// ---- Pool ----
add('pool: pulls, long and short', { page: POOL, screen: 'big', seed: 60 }, async (r) => {
  await shoot(r, 0.01, 0.12); await r.pic('let go'); await pictures(r, 6, 200); await r.down(0.5, 0.6); await r.run(100); await r.up(); await r.pic('a touch while it moves'); await r.run(9000); await r.quiet();
  await shoot(r, 0.01, 0.003); await r.run(300); await r.quiet(); await shoot(r, -0.2, 0.05); await pictures(r, 4, 300); await r.run(9000); await r.pic('at rest');
});
add('pool: the edges, two fingers, a finger that is taken', { page: POOL, seed: 61 }, async (r) => {
  await r.down(0.02, 0.6); await r.move(0.4, 0.6); await r.run(60); await r.up(); await r.run(60); await r.pic('an edge starts nothing'); await r.down(0.5, 0.6); await r.down(0.7, 0.6, 1); await drag(r, [[0.8, 0.8]], 1); await drag(r, [[0.45, 0.75]]); await r.pic('aim'); await r.up(1); await r.run(60); await r.cancel(); await r.pic('taken'); await r.run(100); await r.quiet();
  await r.down(0.5, 0.5); await drag(r, [[0.99, 0.99]]); await r.pic('out at the corner'); await r.up(); await r.run(2000); await r.pic();
});
add('pool: behind another app', { page: POOL, seed: 62 }, async (r) => {
  await r.down(0.5, 0.6); await drag(r, [[0.5, 0.7]]); await r.hide(true); await r.run(1000); await r.hide(false); await r.pic('the pull is gone'); await r.run(100); await r.up(); await r.run(200); await r.pic();
  await shoot(r, 0.02, 0.15); await r.run(400); await r.hide(true); await r.run(5000); await r.pic('hidden'); await r.hide(false); await r.pic('back, before a frame'); await r.run(500); await r.pic('it goes on'); await r.hide(true); await r.hide(false); await r.run(300); await r.fire('pagehide'); await r.fire('pageshow'); await r.run(8000); await r.pic('at rest'); await r.quiet();
  await r.down(0.5, 0.6); await drag(r, [[0.5, 0.7]]); await r.fire('pagehide'); await r.fire('pageshow'); await r.run(100); await r.pic('back from the memory: the pull is gone'); await r.up(); await r.run(100);
});
add('pool: the phone is turned: a fresh table', { page: POOL, screen: 'big', seed: 63 }, async (r) => { await shoot(r, 0.02, 0.15); await r.run(500); await r.size(915, 412); await r.pic('before a frame'); await r.run(300); await r.pic(); await r.size(412, 915); await r.run(100); await r.down(0.5, 0.6); await drag(r, [[0.5, 0.7]]); await r.size(412, 880); await r.pic('the pull is gone'); await r.up(); await r.run(200); await r.pic(); await r.quiet(); });
add('pool: the phone changes its colours; reduced motion', { page: POOL, seed: 64 }, async (r) => { await r.bot('pool', 3000); await r.theme('dark'); await r.pic('before a frame'); await r.run(300); await r.motion('reduce'); await r.bot('pool', 20000); await r.pic(); await r.theme('light'); await r.run(200); await r.pic(); });
add('pool: screens of 90, 120 and 30 Hz', { page: POOL, seed: 65, hz: 90 }, async (r) => { await r.bot('pool', 3000); await r.rate(120); await r.bot('pool', 3000); await r.rate(30); await r.bot('pool', 3000); await r.pic(); });
add('pool: until a new rack', { page: POOL, seed: 66, hz: 30, group: 5000 }, async (r) => { for (let i = 0; i < 7; i++) { await r.bot('pool', 60000); await r.pic(); } });

// ---- things that happen while another app is in front, and an error ----
for (const [name, page] of [['hub', ''], ['bricks', BRICKS], ['pool', POOL]]) {
  add(`${name}: turned and dark while behind another app`, { page, screen: 'big', seed: 80 }, async (r) => {
    await r.run(300); await r.hide(true); await r.theme('dark'); await r.run(500); await r.hide(false); await r.pic('dark, before a frame'); await r.run(200); await r.pic('dark');
    await r.hide(true); await r.size(915, 412); await r.run(500); await r.hide(false); await r.pic('turned, before a frame'); await r.run(200); await r.pic('turned'); await r.theme('light'); await r.run(200); await r.pic('light');
  });
  add(`${name}: an error in one frame`, { page, screen: 'small', seed: 81 }, async (r) => {
    if (name === 'bricks') await r.down(0.5, 0.7); else await r.run(100);
    if (name === 'pool') await shoot(r, 0.02, 0.15);
    await r.run(400); await r.fail(); await r.run(1000); await r.pic(); if (name === 'bricks') { await r.up(); await r.down(0.4, 0.7); } await r.run(1000); await r.pic();
  });
}

// ---- vibration ----
for (const vibration of ['app', 'none', 'refused', 'throws']) add(`vibration: ${vibration}`, { screen: 'small', seed: 70, vibration }, async (r) => { await openCard(r, 'bricks'); await r.bot('bricks', 4000); await r.back(); await openCard(r, 'pool'); await r.bot('pool', 5000); await r.pic(); });

// ---- no network: real time, the service worker works. The files are those of sw.js ----
export async function offline(b, server) {
  const out = [], context = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, reducedMotion: 'reduce' }), page = await context.newPage();
  let errors = 0;
  const settled = async (look) => { for (let i = 0; i < 60; i++) { const x = await page.evaluate(look).catch(() => ''); if (x) return x; await page.waitForTimeout(50); } return 'nothing'; };
  page.on('pageerror', () => errors++);
  await page.goto(server.url, { waitUntil: 'load' });
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => true));
  for (let i = 0; i < 100 && !(await page.evaluate(() => !!navigator.serviceWorker.controller)); i++) await page.waitForTimeout(50);
  out.push(`caches: ${(await page.evaluate(() => caches.keys())).map((k) => k.replace(/\d+/, 'N'))}`);
  server.cut(true);
  for (const path of ['', 'index.html', '?from=home', 'games/bricks/', 'games/bricks/index.html', 'games/bricks', 'games/pool/', 'games/pool/index.html', 'games/pool', 'not-there', 'not/there.html']) {
    const got = await page.goto(server.url + path, { waitUntil: 'load' }).then((res) => res.status(), () => 'no page');
    const seen = await settled(() => { const c = document.getElementById('screen'), app = window.__bricks ? 'bricks' : window.__pool ? 'pool' : c && c.dataset.hits ? 'hub' : ''; return c && c.width !== 300 && app ? `${document.title}, ${c.width}x${c.height}, ${app}` : ''; });
    out.push(`no network, /${path}: ${got}, ${seen}, at ${page.url().replace(server.url, '/')}`);
  }
  await page.goto(server.url, { waitUntil: 'load' });
  await settled(() => document.getElementById('screen').dataset.hits ?? '');
  for (const id of ['bricks', 'pool']) {
    const h = JSON.parse(await page.evaluate(() => document.getElementById('screen').dataset.hits))[id];
    await page.touchscreen.tap(h.x, h.y);
    out.push(`no network, the card ${id}: ${await settled(() => { const w = document.querySelector('iframe.shown')?.contentWindow, c = w?.document.getElementById('screen'), app = w?.__bricks ? 'bricks' : w?.__pool ? 'pool' : ''; return c && c.width !== 300 && app ? `${w.document.title}, ${c.width}x${c.height}, ${app}` : ''; })}`);
    await page.evaluate(() => history.back());
    await settled(() => (document.querySelector('iframe') ? '' : 'the hub'));
  }
  out.push(`a file that is no page: ${await page.evaluate(() => fetch('nothing.js').then((r) => r.status, () => 'no answer'))}`);
  server.cut(false);
  out.push(`the network is back, nothing.js: ${await page.evaluate(() => fetch('nothing.js').then((r) => r.status, () => 'no answer'))}`, `errors: ${errors}`);
  await context.close();
  return out;
}

export { RUNS };
