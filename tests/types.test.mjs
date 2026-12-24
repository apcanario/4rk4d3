// The loose type check (apcanario/toolkit, gate/README.md): TypeScript reads the plain modules of the app and finds a wrong name, a wrong
// argument, a wrong use of the browser. By hand: npx tsc -p tsconfig.check.json. After apcanario/rdr tests/types.test.mjs.
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..'), tsc = join(root, 'node_modules/typescript/bin/tsc'), bad = [];
const types = (project) => { const got = spawnSync(process.execPath, [tsc, '--pretty', 'false', '-p', project], { encoding: 'utf8', cwd: root }); return { ok: got.status === 0, said: (got.stdout + got.stderr).trim() }; };
if (!existsSync(tsc)) bad.push('TypeScript is not here: run npm ci');
else {
  const app = types('tsconfig.check.json'), three = types('tests/types-bad/tsconfig.json').said;
  if (!app.ok) bad.push(app.said || 'the check stopped with no word');
  if (three.split('\n').length !== 3 || ![4, 5, 6].every((n) => three.includes(`bad.js(${n},`))) bad.push(`the check does not find the three faults of tests/types-bad/bad.js:\n${three}`);
}
console.log(bad.length ? `types FAILED:\n${bad.join('\n')}` : 'types ok');
process.exitCode = bad.length ? 1 : 0;
