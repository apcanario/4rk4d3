// The proof that a change of the code changes nothing that a person sees or feels.
//   npm run front                       the check: each run against the record
//   npm run front -- plant              planted faults: each one must be found
//   npm run front -- twice              two times the same app: no difference
//   npm run front -- write <commit>     the record again, from a commit of main (never to make a red check green)
//   npm run front -- lines <name>       the lines of the runs whose name begins so
//   --only a,b                          runs whose name begins with a or b
// What it holds, and the known faults of the app: README.md beside this file. The way of work is that of apcanario/esc and apcanario/rdr.
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { availableParallelism } from 'node:os';
import { join } from 'node:path';
import { gunzipSync, gzipSync } from 'node:zlib';
import { browser, HERE, open, pool, ROOT, serve } from './app.mjs';
import { offline, RUNS } from './runs.mjs';
import { PLANTS } from './plants.mjs';

const args = process.argv.slice(2), i = args.indexOf('--only'), only = i < 0 ? null : args.splice(i, 2)[1].split(','), [command = 'check', from] = args;
const RECORD = join(HERE, 'record/run.txt.gz'), WORKERS = 2 * availableParallelism(), t0 = Date.now(), secs = () => Math.round((Date.now() - t0) / 1000);
const SLOW = /until a new rack|played run|sunset to dusk/; // these begin first, so that the last machine is not alone with one
const wanted = (names) => (name) => !names || names.some((n) => name.startsWith(n));

/** { name: [line] } of an app that is served at url. */
async function run(server, names = only) {
  const jobs = Object.keys(RUNS).filter(wanted(names)).sort((p, q) => SLOW.test(q) - SLOW.test(p)), got = {};
  const work = [...jobs.map((name) => async () => {
    const r = await open(b, server.url, RUNS[name].how);
    try { await RUNS[name].go(r); } finally { await r.close(); }
    got[name] = r.out;
  }), ...(wanted(names)('offline') ? [async () => { const s = await serve(server.from, server.plant); try { got.offline = await offline(b, s); } finally { s.close(); } }] : [])];
  await pool(work, WORKERS, (go) => go());
  return got;
}
const app = async (where = ROOT, plant = {}) => Object.assign(await serve(where, plant), { from: where, plant });
const text = (got) => Object.keys(got).sort().map((name) => `## ${name}\n${got[name].join('\n')}`).join('\n');
const read = (t) => Object.fromEntries(t.split(/^## /m).slice(1).map((c) => { const [name, ...l] = c.trimEnd().split('\n'); return [name, l]; }));
/** The first lines that differ in each run. */
function differ(was, now, room = 3) {
  const out = [];
  for (const name of new Set([...Object.keys(was), ...Object.keys(now)])) {
    const a = was[name] ?? [], c = now[name] ?? [], n = Math.max(a.length, c.length), bad = [];
    for (let k = 0; k < n; k++) if (a[k] !== c[k]) bad.push(k);
    if (bad.length) out.push(`  ${name}: ${bad.length} of ${n} lines`, ...bad.slice(0, room).flatMap((k) => [`    was ${a[k] ?? 'no line'}`, `    now ${c[k] ?? 'no line'}`]));
  }
  return out;
}
const count = (got) => { const l = Object.values(got).flat(), n = (re) => l.reduce((s, x) => s + (re.exec(x) ? Number(re.exec(x)[1] ?? 1) : 0), 0);
  return `${Object.keys(got).length} runs, ${n(/ (\d+) pictures /)} frames, ${n(/^ {3}(?:pixels|photo) /)} pictures read pixel for pixel, ${n(/ vibrate /)} vibrations`; };

const b = await browser();
let bad = 0;
try {
  if (command === 'write') {
    if (!from || only) throw new Error('write <commit>: all runs, from a commit of main');
    const commit = execFileSync('git', ['rev-parse', `${from}^{commit}`], { cwd: ROOT }).toString().trim(), s = await app(`git:${commit}`), one = await run(s), two = await run(s), d = differ(one, two);
    s.close();
    if (d.length) throw new Error(`two runs differ\n${d.join('\n')}`);
    writeFileSync(RECORD, gzipSync(`app ${commit}, Chromium ${b.version()}\n${text(one)}\n`, { level: 9 }));
    console.log(`the record: ${count(one)}, equal two times, from ${commit}; ${secs()} s`);
  } else if (command === 'lines') {
    const s = await app(); console.log(text(await run(s, [from ?? '']))); s.close();
  } else if (command === 'twice') {
    const s = await app(from), one = await run(s), d = differ(one, await run(s)); s.close(); bad = d.length;
    console.log(`${count(one)}, two times: ${bad ? `DIFFERENT\n${d.join('\n')}` : 'EQUAL'}; ${secs()} s`);
  } else if (command === 'plant') {
    const was = read(gunzipSync(readFileSync(RECORD)).toString()), list = PLANTS.filter((p) => wanted(only)(p.name));
    const clean = await app();
    const same = differ(Object.fromEntries(Object.entries(was).filter(([k]) => wanted(list.flatMap((p) => p.runs))(k))), await run(clean, list.flatMap((p) => p.runs)));
    clean.close();
    if (same.length) throw new Error(`the app with no plant is not equal to the record, so a plant proves nothing\n${same.join('\n')}`);
    let n = 0;
    await pool(list, 4, async ({ name, files, runs, stuck }) => { // each has its own server and its own pages
      const s = await app(ROOT, files), got = await run(s, runs).catch((e) => { if (stuck) return { 'the run cannot go on': [e.message.split('\n')[0]] }; bad++; console.log(`BROKEN PLANT: ${name}: ${e.message.split('\n')[0]}`); return null; }); s.close();
      if (!got) return; // the app did not start: that proves nothing
      if (!Object.keys(got).length) throw new Error(`${name}: no such run`);
      const d = differ(Object.fromEntries(Object.entries(was).filter(([k]) => wanted(runs)(k))), got, 1);
      if (d.length) { n++; console.log(`found: ${name}\n${d.slice(0, 3).join('\n')}`); } else { bad++; console.log(`NOT FOUND: ${name}`); }
    });
    console.log(`${n} planted faults found, ${bad} not found; ${secs()} s`);
  } else if (command === 'check') {
    const all = gunzipSync(readFileSync(RECORD)).toString(), was = Object.fromEntries(Object.entries(read(all)).filter(([k]) => wanted(only)(k))), s = await app(from), now = await run(s), d = differ(was, now); s.close();
    bad = d.length + (Object.keys(now).length ? 0 : 1);
    if (bad) console.log(`the record is of ${all.split('\n')[0]}\n${d.join('\n')}`);
    console.log(`${bad ? 'DIFFERENT' : 'EQUAL'}: ${count(now)}; ${secs()} s; Chromium ${b.version()}`);
  } else throw new Error(`no command ${command}`);
} finally { await b.close(); }
process.exitCode = bad ? 1 : 0;
