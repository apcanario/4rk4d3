// shared/tokens.css and shared/tokens.values.js are built from design/tokens.json (npm run tokens) and committed.
// This fails when either differs. Node alone, like the other checks. From apcanario/rdr tests/tokens.test.mjs,
// with at-rules (the dark block), the JS values and the $value check added, and no dependence on declaration order.
import { readFileSync } from 'node:fs';
import { valuesModule } from '../tools/build-tokens-js.mjs';
const NS = 'com.apcanario.toolkit';
const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const doc = JSON.parse(read('design/tokens.json'));
const base = doc.sets[doc.$extensions[NS].base ?? 'light'];
const value = (name, t) => {
  const spelled = t.$extensions?.[NS]?.css, alias = /^\{[\w-]+\.([\w-]+)\}$/.exec(t.$value);
  if (alias) return spelled ?? `var(--${alias[1]})`;
  // Every value here is a plain colour: $value (hex and components) and the css spelling must say the same colour.
  const rgb = /^#[0-9a-f]{6}$/i.test(spelled ?? '') && [1, 3, 5].map((i) => parseInt(spelled.slice(i, i + 2), 16));
  if (!rgb || t.$value?.hex?.toLowerCase() !== spelled.toLowerCase() || rgb.some((v, i) => Math.round(t.$value.components[i] * 255) !== v))
    throw new Error(`tokens FAILED: ${name}: $value and the css spelling differ in design/tokens.json`);
  return spelled;
};
// The order of declarations inside one block carries no meaning (each name is there once) and the builder's order
// follows tiers and aliases, so both sides are compared with each run of declarations sorted.
const sorted = (text) => {
  const out = [], run = [];
  for (const line of text.split('\n')) {
    if (/^\s*--[\w-]+:/.test(line)) run.push(line);
    else out.push(...run.splice(0).sort(), line);
  }
  return out.join('\n');
};
const css = doc.$extensions[NS].targets.map(({ set, at, selector }) => {
  const own = doc.sets[set], lines = [];
  for (const tier of Object.keys(own))
    for (const [name, t] of Object.entries(own[tier])) lines.push(`--${name}: ${value(name, t)};`);
  return [...at, selector].reduceRight((body, head) => [`${head} {`, ...body.map((l) => `  ${l}`), '}'], lines).join('\n') + '\n';
}).join('');
for (const [file, want, norm] of [['shared/tokens.css', css, sorted], ['shared/tokens.values.js', valuesModule(doc), (x) => x]]) {
  if (norm(read(file)) === norm(want)) console.log(`tokens ok: ${file}`);
  else { console.log(`tokens FAILED: ${file} differs from design/tokens.json. Run: npm run tokens. Expected:\n${want}`); process.exitCode = 1; }
}
