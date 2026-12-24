// Random numbers from a seed (mulberry32): the same seed gives the same numbers, in each app and on each phone.

/**
 * One row of numbers. `next` gives the next one, from 0 up to but not 1. `clone` gives a second row that goes on from here with the same numbers, on its own.
 * @typedef {{ next: () => number, clone: () => Rng }} Rng
 */

/**
 * @param {number} seed a whole number; only its last 32 bits count
 * @returns {Rng}
 */
export function rng(seed) {
  let a = seed >>> 0;
  return {
    next() {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), a | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    },
    clone: () => rng(a),
  };
}

/**
 * One item of the list. It takes one number.
 * @template T
 * @param {Rng} r
 * @param {readonly T[]} items not empty
 * @returns {T}
 */
export const pick = (r, items) => items[Math.floor(r.next() * items.length)];

/**
 * The same list in a new order: it changes the list and gives it back. It takes one number less than the list is long.
 * @template T
 * @param {Rng} r
 * @param {T[]} items
 * @returns {T[]}
 */
export function shuffle(r, items) {
  for (let i = items.length - 1; i > 0; i--) {
    const j = Math.floor(r.next() * (i + 1));
    [items[i], items[j]] = [items[j], items[i]];
  }
  return items;
}
