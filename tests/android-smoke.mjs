// The emulator walk without an emulator: the real tools/android-smoke.sh and its judge, with a stand-in `adb` over Chromium
// at the screen of the emulator (1080 x 2400, 420 dpi). It proves that the taps land, that back is walked right, and that
// the judge says no to a fault. It proves nothing about the APK, the WebView or Android. By hand: node tests/android-smoke.mjs
import { spawn } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { browser, ROOT, serve } from './front/app.mjs';

const PKG = 'io.github.apcanario.rlx', RATIO = 2.625, temp = mkdtempSync(join(tmpdir(), 'rlx-smoke-')), b = await browser();
const wait = (ms) => new Promise((done) => setTimeout(done, ms));

/** One phone: css is the width in CSS px (411 gives 1079 px and scale 7, 412 gives 1082 and scale 8, as a phone of 1080). */
async function walk(name, { css = 412, back = 'key', script = (t) => t, plant = {} }) {
  const dir = join(temp, name), site = await serve(ROOT, plant), logs = [], shakes = [], odd = [];
  mkdirSync(join(dir, 'bin'), { recursive: true });
  const context = await b.newContext({ viewport: { width: css, height: Math.floor((css * 2400) / 1080) }, deviceScaleFactor: RATIO, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  await context.exposeFunction('__shake', (ms) => { shakes.push(ms); });
  await context.addInitScript(() => { /** @type {any} */ (window).Capacitor = { isNativePlatform: () => true, Plugins: { RlxHaptics: { vibrate: async ({ ms }) => /** @type {any} */ (window).__shake(ms) } } }; });
  const page = await context.newPage(), cdp = await context.newCDPSession(page);
  page.on('console', (m) => logs.push(`${m.type() === 'error' ? 'E' : 'I'} Capacitor/Console: ${m.text()}`));
  page.on('pageerror', (e) => logs.push(`E Capacitor/Console: Uncaught ${e.message}`));
  let front = false, gestures = false;
  const touch = async (type, ...at) => { await cdp.send('Input.dispatchTouchEvent', { type, touchPoints: at.length ? [{ x: at[0] / RATIO, y: at[1] / RATIO }] : [] }); };
  const goBack = async () => { if (await page.evaluate(() => !!(history.state && history.state.rlx))) await page.evaluate(() => history.back()); else front = false; };
  const answers = [
    [/^exec-out screencap -p$/, () => page.screenshot()],
    [/^shell am start -W -n (\S+)\//, async (pkg) => { await page.goto(site.url); front = pkg === PKG; }],
    [/^shell dumpsys activity activities$/, () => `  topResumedActivity=ActivityRecord{1 u0 ${front ? `${PKG}/.MainActivity` : 'com.android.launcher/.Home'} t1}`],
    [/^shell dumpsys vibrator_manager$/, () => shakes.map((ms) => `  duration: ${ms}ms, opPkg: ${PKG}`).join('\n')],
    [/^shell input tap (\d+) (\d+)$/, async (x, y) => { await touch('touchStart', x, y); await wait(60); await touch('touchEnd'); }],
    [/^shell input swipe (\d+) (\d+) (\d+) (\d+) (\d+)$/, async (x0, y0, x1, y1) => {
      await touch('touchStart', x0, y0);
      if (gestures && x0 < 60) { await touch('touchCancel'); return goBack(); } // the system takes a swipe from the edge
      for (let i = 1; i <= 8; i++) { await touch('touchMove', x0 + ((x1 - x0) * i) / 8, y0 + ((y1 - y0) * i) / 8); await wait(16); }
      return touch('touchEnd');
    }],
    [/^shell input keyevent KEYCODE_BACK$/, goBack],
    [/^shell cmd overlay enable-exclusive .*navbar.gestural$/, () => { gestures = true; }],
    [/^shell settings get secure navigation_mode$/, () => (gestures ? '2' : '0')],
    [/^shell wm size$/, () => 'Physical size: 1080x2400'],
    [/^shell wm density$/, () => 'Physical density: 420'],
    [/^shell getprop ro.build.version.sdk$/, () => '35'],
    [/^logcat -d$/, () => logs.join('\n')],
    [/^(logcat -c|install -r .+|shell settings put .+|shell input keyevent KEYCODE_HOME)$/, () => ''],
  ];
  const adb = createServer(async (req, res) => {
    let line = '';
    for await (const part of req) line += part;
    line = line.trimEnd().split('\n').join(' ');
    try {
      for (const [is, go] of answers) { const m = is.exec(line); if (m) return res.end((await go(...m.slice(1).map((x) => (/^\d+$/.test(x) ? Number(x) : x)))) ?? ''); }
      odd.push(`adb ${line}: the stand-in does not know it`);
    } catch (e) { odd.push(`adb ${line}: ${e.message}`); }
    res.end();
  });
  await new Promise((done) => adb.listen(0, '127.0.0.1', () => done()));
  const tool = (file, text) => { writeFileSync(join(dir, 'bin', file), text); chmodSync(join(dir, 'bin', file), 0o755); };
  tool('adb', `#!/bin/bash\nprintf '%s\\n' "$@" | curl -s --noproxy '*' --data-binary @- http://127.0.0.1:${adb.address().port}/\n`);
  tool('sleep', '#!/bin/bash\nexec /bin/sleep 0.6\n'); // the waits of the script are for a slow emulator
  tool('smoke.sh', script(readFileSync(join(ROOT, 'tools/android-smoke.sh'), 'utf8')));
  const run = spawn('bash', [join(dir, 'bin/smoke.sh'), 'none.apk', join(dir, 'out'), back], { cwd: ROOT, env: { ...process.env, PATH: `${join(dir, 'bin')}:${process.env.PATH}` } });
  let said = '';
  for (const s of [run.stdout, run.stderr]) s.on('data', (d) => { said += d; });
  const code = await new Promise((done) => run.on('close', done));
  await context.close(); adb.close(); site.close();
  return { code, said: said.replace(/^SHOT .*\n/gm, ''), odd, shakes };
}

const bad = [], change = (from, to) => (t) => { if (!t.includes(from)) throw new Error(`no ${from} to change`); return t.replace(from, to); };
const judge = async (name, how, wanted) => {
  const { code, said, odd, shakes } = await walk(name, how), fails = said.split('\n').filter((l) => l.startsWith('FAIL'));
  const ok = !odd.length && (wanted ? code === 1 && fails.some((l) => l.includes(wanted)) : code === 0 && shakes.length > 0);
  console.log(`${ok ? 'PASS' : 'FAIL'} ${name}: exit ${code}, ${shakes.length} vibrations${fails.length ? `, ${fails[0]}` : ''}`);
  if (!ok) bad.push(`${name}\n${odd.join('\n')}\n${said}`);
};
try {
  await Promise.all([
    judge('the key, a picture of scale 7', { css: 411 }),
    judge('the gesture, a picture of scale 8', { back: 'gesture' }),
    judge('a tap beside the card', { script: change('$(sx 780) $(sy 1990)', '$(sx 780) $(sy 1407)') }, 'a tap on the Pool card'),
    judge('an error in Bricks', { plant: { 'games/bricks/bricks.js': (t) => `${t}\nsetTimeout(() => { throw new Error('planted'); }, 100);\n` } }, 'no page errors'),
    judge('a hub that does not say it is drawn', { plant: { 'hub/main.js': change("console.log('release: page ready')", '0') } }, 'the hub says that it is drawn'),
  ]);
} finally { await b.close(); rmSync(temp, { recursive: true, force: true }); }
if (bad.length) console.log(bad.join('\n\n'));
process.exitCode = bad.length ? 1 : 0;
