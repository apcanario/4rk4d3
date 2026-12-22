// shared/tokens.values.js is built from design/tokens.json (npm run tokens) and committed. This fails when it differs.
// Node alone, like the other checks. The CSS file of the same source, shared/tokens.css, is checked by the toolkit's
// tools/tokens.mjs, which also fails when a token's $value and css spelling differ. tests/all.sh runs both.
import { readFileSync } from 'node:fs';
import { valuesModule } from '../tools/build-tokens-js.mjs';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const want = valuesModule(JSON.parse(read('design/tokens.json')));
if (read('shared/tokens.values.js') === want) console.log('tokens ok: shared/tokens.values.js');
else { console.log(`tokens FAILED: shared/tokens.values.js differs from design/tokens.json. Run: npm run tokens. Expected:\n${want}`); process.exitCode = 1; }
