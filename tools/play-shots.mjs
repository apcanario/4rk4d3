// The Play pictures from the real app, on the held clock and the fixed chance of tests/front: the same pictures each time (npm run play:shots).
// The phone screenshots (1080 x 1920) are the page as a person sees it. The feature graphic (1024 x 500) is the hub on a wide screen.
import { join } from 'node:path';
import { browser, open, ROOT, SCREENS, serve } from '../tests/front/app.mjs';

const BRICKS = 'games/bricks/index.html', POOL = 'games/pool/index.html', TO = process.argv[2] ?? join(ROOT, 'docs/play');
Object.assign(SCREENS, { play: [360, 640, 3], feature: [1024, 500, 1] });

/** A pull that is held, so that the picture shows the aim. */
const aim = async (r, [x0, y0] = [0.5, 0.6], [x, y] = [0.535, 0.74]) => { await r.down(x0, y0); await r.run(40); await r.move((x0 + x) / 2, (y0 + y) / 2); await r.run(40); await r.move(x, y); await r.run(60); };
const PICTURES = [
  ['screenshots/1-hub.png', { screen: 'play', seed: 11 }, (r) => r.run(6000)],
  ['screenshots/2-bricks.png', { screen: 'play', seed: 21, page: BRICKS }, (r) => r.bot('bricks', 24000)],
  ['screenshots/3-pool.png', { screen: 'play', seed: 31, page: POOL }, async (r) => { await r.run(1200); await aim(r); }],
  ['screenshots/4-bricks-dark.png', { screen: 'play', seed: 22, page: BRICKS, dark: true }, (r) => r.bot('bricks', 40000)],
  ['screenshots/5-pool-dark.png', { screen: 'play', seed: 32, page: POOL, dark: true }, async (r) => { await r.bot('pool', 30000); await r.run(12000); await aim(r, [0.6, 0.83], [0.414, 0.905]); }],
  ['feature-graphic-1024x500.jpg', { screen: 'feature', seed: 11 }, (r) => r.run(6000)],
];

const site = await serve(), b = await browser();
try {
  for (const [name, how, go] of PICTURES) {
    const r = await open(b, site.url, how);
    await go(r);
    await r.page.screenshot({ path: join(TO, name), ...(name.endsWith('.jpg') ? { type: 'jpeg', quality: 95 } : {}) });
    await r.close();
    console.log(name);
  }
} finally { await b.close(); site.close(); }
