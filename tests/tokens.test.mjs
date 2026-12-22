// shared/tokens.css and shared/tokens.values.js are built from design/tokens.json (npm run tokens) and committed.
// This fails when either differs. Node alone, like the other checks. From apcanario/rdr tests/tokens.test.mjs,
// with at-rules (the dark block) and the JS values added.
import { readFileSync } from 'node:fs';
import { valuesModule } from '../tools/build-tokens-js.mjs';
const NS = 'com.apcanario.toolkit';
const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const doc = JSON.parse(read('design/tokens.json'));
const base = doc.sets[doc.$extensions[NS].base ?? 'light'];
const value = (name, t) => {
  const spelled = t.$extensions?.[NS]?.css, alias = /^\{\w+\.([\w-]+)\}$/.exec(t.$value);
  if (spelled !== undefined) return spelled;
  if (alias) return `var(--${alias[1]})`;
  if (t.$type === 'dimension') return `${t.$value.value}${t.$value.unit}`;
  throw new Error(`${name}: give the token a css spelling in design/tokens.json`);
};
const css = doc.$extensions[NS].targets.map(({ set, at, selector }) => {
  const own = doc.sets[set], lines = [];
  for (const tier of Object.keys({ ...base, ...own }))
    for (const [name, t] of Object.entries({ ...base[tier], ...own[tier] }))
      if (name in (own[tier] ?? {})) lines.push(`--${name}: ${value(name, t)};`);
  return [...at, selector].reduceRight((body, head) => [`${head} {`, ...body.map((l) => `  ${l}`), '}'], lines).join('\n') + '\n';
}).join('');
for (const [file, want] of [['shared/tokens.css', css], ['shared/tokens.values.js', valuesModule(doc)]]) {
  if (read(file) === want) console.log(`tokens ok: ${file}`);
  else { console.log(`tokens FAILED: ${file} differs from design/tokens.json. Run: npm run tokens. Expected:\n${want}`); process.exitCode = 1; }
}
