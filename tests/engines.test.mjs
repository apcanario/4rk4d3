// The engines of the toolkit give rlx what its own code gave before (restructure row RLX-1). The old code stands here, as it was on main at e99ef01.
import assert from 'node:assert/strict';
import { rng } from '../engines/random.js';

// ---- random: the specks and starfish of Pool (games/pool/pool.js:82 then) ----
const old = (start) => {
  let s = start >>> 0;
  return () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};
// Pool gives a share of 2^32 as its seed, with a fraction: the engine must cut it as `>>> 0` did
const SEEDS = [0, 1, 7, 42, 0x7fffffff, 0x80000000, 4294967295, 0.5, 2147483648.75, 4294967295.9, 0.123456789 * 2 ** 32];
for (const seed of SEEDS) {
  const a = old(seed), b = rng(seed).next;
  for (let i = 0; i < 100000; i++) if (a() !== b()) assert.fail(`random: seed ${seed}, number ${i}`);
}
console.log(`random: ${SEEDS.length} seeds, ${SEEDS.length * 100000} numbers, all equal`);
