#!/usr/bin/env node
// design/tokens.json to shared/tokens.values.js: the token values as a module, for shared/tokens.js.
// The canvas needs the values the moment a page's script runs, so they are imported, not read from the CSS.
// shared/tokens.css is built from the same file by the toolkit's builder. No dependency.
//   node tools/build-tokens-js.mjs      (npm run tokens builds both)

import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const NS = 'com.apcanario.toolkit';
const ROOT = new URL('../', import.meta.url);

/** The text of shared/tokens.values.js for the token file as it is now. */
export function valuesModule(doc = JSON.parse(readFileSync(new URL('design/tokens.json', ROOT), 'utf8'))) {
  const base = doc.sets[doc.$extensions[NS].base ?? 'light'];
  const sets = doc.$extensions[NS].targets.map(({ set }) => {
    const all = {};
    for (const tier of Object.keys({ ...base, ...doc.sets[set] })) Object.assign(all, base[tier], doc.sets[set][tier]);
    const lines = Object.entries(all).map(([name, t]) => {
      const css = t.$extensions?.[NS]?.css;
      // Only plain colours: the JS mixes read #RRGGBB and nothing else.
      if (!/^#[0-9A-Fa-f]{6}$/.test(css)) throw new Error(`${set} ${name}: the css spelling must be #RRGGBB`);
      return `    '${name}': '${css}',\n`;
    });
    return `  ${set}: Object.freeze({\n${lines.join('')}  }),\n`;
  });
  return '// Generated from design/tokens.json by tools/build-tokens-js.mjs (npm run tokens). Do not edit.\n'
    + `export const VALUES = Object.freeze({\n${sets.join('')}});\n`;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  writeFileSync(new URL('shared/tokens.values.js', ROOT), valuesModule());
}
