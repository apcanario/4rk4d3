// The files that came from the toolkit are as they came. Copy to the tests of the app: node tests/taken.mjs lib engines
// It does what `take.py --check <folder>` does, with no clone of the toolkit. Exit 1, and a line for each file.
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
const bad = [], folders = process.argv.slice(2);
if (!folders.length) bad.push('name the folders: node tests/taken.mjs lib engines');
for (const dir of folders) {
  if (!existsSync(`${dir}/lock.json`)) { bad.push(`${dir}: no lock.json`); continue; }
  const lock = JSON.parse(readFileSync(`${dir}/lock.json`, 'utf8')), names = Object.keys(lock.files ?? {});
  const there = readdirSync(dir, { recursive: true, withFileTypes: true }).filter(f => f.isFile()).map(f => `${f.parentPath}/${f.name}`.replaceAll('\\', '/').slice(dir.length + 1));
  if (lock.repo !== 'apcanario/toolkit' || !/^[0-9a-f]{40}$/.test(lock.commit) || !names.length) bad.push(`${dir}/lock.json: it does not name the repo, one whole commit and a file`);
  for (const f of names) {
    if (!there.includes(f)) bad.push(`${dir}/${f}: missing`);
    else if (createHash('sha256').update(readFileSync(`${dir}/${f}`)).digest('hex') !== lock.files[f]) bad.push(`${dir}/${f}: edited by hand. Change it in ${lock.repo} and take it again`);
  }
  for (const f of there) if (f !== 'lock.json' && !names.includes(f)) bad.push(`${dir}/${f}: not in the lock`);
}
console.log(bad.join('\n') || `${folders.join(', ')}: each file is the one of the lock`);
process.exitCode = bad.length ? 1 : 0;
