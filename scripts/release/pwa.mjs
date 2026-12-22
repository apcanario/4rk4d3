// Can the built web app be installed and does it start with no network? From apcanario/toolkit release/: change it there.
//   node scripts/release/pwa.mjs [folder]        folder: the built app (default dist)
// It serves the folder, asks Chromium for its own install errors, then stops the server and loads the page again.
import { existsSync, mkdtempSync, readFileSync, rmSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { extname, join, normalize, resolve, sep } from 'node:path';

const require = createRequire(join(process.cwd(), 'package.json'));
const { chromium } = require('@playwright/test');

const dir = resolve(process.argv[2] ?? 'dist');
if (!existsSync(join(dir, 'index.html'))) {
  console.error(`pwa: ${dir}/index.html does not exist (build first)`);
  process.exit(1);
}

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.woff2': 'font/woff2' };
const server = createServer((req, res) => {
  const path = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname));
  let file = join(dir, path);
  if (file !== dir && !file.startsWith(dir + sep)) file = dir;
  if (existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
  if (!existsSync(file)) return res.writeHead(404).end();
  res.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream' }).end(readFileSync(file));
});
await new Promise(done => server.listen(0, '127.0.0.1', done));
const url = `http://127.0.0.1:${server.address().port}/`;
const stop = () => new Promise(done => { server.closeAllConnections(); server.close(done); });

const bad = [];
const profile = mkdtempSync(join(tmpdir(), 'pwa-'));
// A kept profile: in a private one, Chromium says that nothing can be installed.
const fallback = '/opt/pw-browsers/chromium';
const context = await chromium.launchPersistentContext(profile, { channel: 'chromium' })
  .catch(() => chromium.launchPersistentContext(profile, { executablePath: fallback }));
try {
  const page = context.pages()[0] ?? await context.newPage();
  await page.goto(url);
  const cdp = await context.newCDPSession(page);
  const got = await cdp.send('Page.getAppManifest');
  if (!got.data) bad.push('the page links no manifest that loads');
  else {
    for (const e of got.errors) bad.push(`manifest: ${e.message}`);
    const m = JSON.parse(got.data);
    for (const key of ['start_url', 'theme_color', 'background_color']) if (!m[key]) bad.push(`manifest: no ${key}`);
    if (!m.name && !m.short_name) bad.push('manifest: no name');
    if (!['standalone', 'fullscreen', 'minimal-ui'].includes(m.display)) bad.push('manifest: display is not standalone, fullscreen or minimal-ui');
    for (const size of [192, 512]) {
      const icon = (m.icons ?? []).find(i => i.sizes?.split(' ').includes(`${size}x${size}`));
      if (!icon) { bad.push(`manifest: no ${size}x${size} icon`); continue; }
      const real = await page.evaluate(async src => {
        const img = new Image();
        img.src = src;
        try { await img.decode(); } catch { return null; }
        return `${img.naturalWidth}x${img.naturalHeight}`;
      }, new URL(icon.src, got.url).href);
      if (!real) bad.push(`icon ${icon.src} does not load`);
      else if (!icon.src.endsWith('.svg') && real !== `${size}x${size}`) bad.push(`icon ${icon.src} is ${real}, the manifest says ${size}x${size}`);
    }
  }
  const { installabilityErrors } = await cdp.send('Page.getInstallabilityErrors');
  for (const e of installabilityErrors) bad.push(`Chromium cannot install it: ${e.errorId}`);

  const worker = await page.evaluate(() => Promise.race([
    navigator.serviceWorker.ready.then(() => true), new Promise(done => setTimeout(done, 8000, false))]));
  if (!worker) bad.push('no service worker takes the page: it cannot start offline');
  else {
    // Digits aside: a clock or a counter may differ. With no text (a canvas), the pictures are compared by their size.
    const words = async () => (await page.locator('body').innerText()).replace(/\d+/g, '0').replace(/\s+/g, ' ').trim();
    const picture = () => page.screenshot({ animations: 'disabled' });
    await page.reload();
    await page.waitForLoadState('load');
    await page.waitForTimeout(500);
    const before = await words(), shot = await picture();
    await stop();
    const lost = new Set();
    page.on('requestfailed', r => { if (r.url().startsWith(url) && !r.url().endsWith('/favicon.ico')) lost.add(r.url().slice(url.length)); });
    page.on('pageerror', e => bad.push(`offline, a script error: ${e.message}`));
    try {
      await page.reload({ timeout: 8000 });
      await page.waitForTimeout(500);
      if (before) {
        if (await words() !== before) bad.push('offline, the page does not show the same text');
      } else {
        const now = await picture(), ratio = now.length / shot.length;
        if (!now.equals(shot) && (ratio < 0.7 || ratio > 1.4)) bad.push('offline, the page does not show the same picture');
      }
      for (const file of lost) bad.push(`offline, ${file || 'the page'} does not load`);
    } catch (e) {
      bad.push(`offline, the page does not load: ${e.message.split('\n')[0]}`);
    }
  }
} finally {
  await context.close();
  if (server.listening) await stop();
  rmSync(profile, { recursive: true, force: true });
}
console.log(bad.length ? bad.map(b => `pwa: ${b}`).join('\n') : 'pwa: OK (manifest, icons, installable, starts offline)');
process.exit(bad.length ? 1 : 0);
