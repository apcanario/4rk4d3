// The Play pictures (npm run play:shots, which makes the icons first). The screens are the real app, on the held clock and the fixed chance
// of tests/front: the same pictures each time. Each phone screenshot (1080 x 1920) is one of them in a frame: a caption, one circle, the screen.
// The feature graphic (1024 x 500) is the mark of design/icon.svg, large.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { browser, open, ROOT, SCREENS, serve } from '../tests/front/app.mjs';

const BRICKS = 'games/bricks/index.html', POOL = 'games/pool/index.html', TO = process.argv[2] ?? join(ROOT, 'docs/play');
// The frame, the same in each app of the family. A row of 6 circles would go from margin to margin; the app has place 6.
const W = 1080, H = 1920, SIDE = 80, TOP = 320, FOOT = 80, R = 34, PLACE = 6, GROUND = '#1c1d1f', GREEN = '#B8E05A';
// The app draws in whole pixels, so its look depends on the size of the screen: the shape is that of the frame (920 x 1520), taken 1920 pixels
// high as a phone has them (then Pool has its narrowest sides), and made smaller to fit: nothing is cut or stretched.
Object.assign(SCREENS, { play: [368, 608, 1920 / 608] });
const FONT = readFileSync(join(ROOT, 'node_modules/@fontsource/dm-sans/files/dm-sans-latin-800-normal.woff2')).toString('base64');
const LETTERS = readFileSync(join(ROOT, 'design/icon.svg'), 'utf8').match(/<path .*?\/>/)[0];
const svg = (w, h, inside) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="${GROUND}"/>${inside}</svg>`;
const circle = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${GREEN}"/>`;
const BANNER = svg(1024, 500, `<g transform="translate(72 285) scale(6.3889) translate(-10 -58)">${LETTERS}</g>${circle(918, 400, 34)}`);
const frame = (caption, shot) => svg(W, H, `<text x="${SIDE}" y="160" fill="#fff" style="font:800 76px 'DM Sans'">${caption}</text>
  ${circle(SIDE + R + (PLACE - 1) * (W - 2 * SIDE - 2 * R) / 5, 240, R)}
  <clipPath id="screen"><rect x="${SIDE}" y="${TOP}" width="${W - 2 * SIDE}" height="${H - TOP - FOOT}" rx="24"/></clipPath>
  <image x="${SIDE}" y="${TOP}" width="${W - 2 * SIDE}" height="${H - TOP - FOOT}" clip-path="url(#screen)" href="data:image/png;base64,${shot.toString('base64')}"/>`);

/** Draws one picture of the kit, without alpha. A caption that is too wide for the frame is an error. */
async function draw(b, name, w, h, picture) {
  const page = await b.newPage({ viewport: { width: w, height: h } });
  await page.setContent(`<style>@font-face{font-family:'DM Sans';font-weight:800;src:url(data:font/woff2;base64,${FONT})}body{margin:0}svg{display:block}</style>${picture}`);
  const wide = await page.evaluate(async () => { await document.fonts.load("800 76px 'DM Sans'"); await document.fonts.ready; return document.querySelector('text')?.getComputedTextLength() ?? 0; });
  if (wide > W - 2 * SIDE) throw new Error(`${name}: the caption is ${Math.round(wide)} px wide, the frame has ${W - 2 * SIDE}`);
  await page.screenshot({ path: join(TO, name) });
  await page.close();
  console.log(name);
}

/** A pull that is held, so that the picture shows the aim. */
const aim = async (r, [x0, y0] = [0.5, 0.6], [x, y] = [0.535, 0.74]) => { await r.down(x0, y0); await r.run(40); await r.move((x0 + x) / 2, (y0 + y) / 2); await r.run(40); await r.move(x, y); await r.run(60); };
const PICTURES = [
  ['screenshots/1-hub.png', 'Calm one-thumb games', { screen: 'play', seed: 11 }, (r) => r.run(6000)],
  ['screenshots/2-bricks.png', 'The wall never ends', { screen: 'play', seed: 21, page: BRICKS }, (r) => r.bot('bricks', 24000)],
  ['screenshots/3-pool.png', 'Pull back', { screen: 'play', seed: 31, page: POOL }, async (r) => { await r.run(1200); await aim(r); }],
  ['screenshots/4-bricks-dark.png', 'Light or dark mode', { screen: 'play', seed: 22, page: BRICKS, dark: true }, (r) => r.bot('bricks', 40000)],
  ['screenshots/5-pool-dark.png', 'Pot any ball', { screen: 'play', seed: 32, page: POOL, dark: true }, async (r) => { await r.bot('pool', 30000); await r.run(12000); await aim(r, [0.35, 0.8], [0.514, 0.706]); }],
];

const site = await serve(), b = await browser();
try {
  await draw(b, 'feature-graphic-1024x500.png', 1024, 500, BANNER);
  await Promise.all(PICTURES.map(async ([name, caption, how, go]) => {
    const r = await open(b, site.url, how);
    await go(r);
    const shot = await r.page.screenshot();
    await r.close();
    await draw(b, name, W, H, frame(caption, shot));
  }));
} finally { await b.close(); site.close(); }
