// Haptics: one call that makes the phone vibrate, or does nothing.

let last = -Infinity;

/**
 * @param {number | number[]} pattern milliseconds, or [on, off, on, ...]
 * @param {number} [gap] milliseconds: a call that comes sooner after the last one is left out, so many fingers cannot make one long buzz
 * @param {string | { vibrate: (o: { ms: number | number[] }) => unknown } | null} [plugin] for the phone app: see haptics-native.js. Not used here
 * @returns {boolean} true when the browser took it. An iPhone and a desk have no vibration
 */
export function buzz(pattern, gap = 0, plugin) {
  const now = performance.now();
  if (now - last < gap) return false;
  last = now;
  try { return globalThis.navigator?.vibrate?.(pattern) ?? false; } catch { return false; }
}
