// Haptics in the phone app: a plugin of the app vibrates. The browser of the phone waits for a first touch before it vibrates, and a plugin does not.
// With no bridge or no plugin, as in a browser, the web file does it, and that is silent where there is no vibration.
import { buzz as web } from './haptics.js';

const LEAST = 40; // ms: each call goes over the bridge, so many small ones would come late and as one long buzz
let last = -Infinity;

/**
 * @param {number | number[]} pattern milliseconds, or [on, off, on, ...]
 * @param {number} [gap] milliseconds: a call that comes sooner after the last one is left out. Less than 40 counts as 40 here
 * @param {string | { vibrate: (o: { ms: number | number[] }) => unknown } | null} [plugin] the app's own plugin, or its name in the bridge of this page. It gets { ms }: the pattern as it is
 * @returns {boolean} true when the plugin or the browser took it
 */
export function buzz(pattern, gap = 0, plugin) {
  const now = performance.now();
  if (now - last < Math.max(gap, LEAST)) return false;
  last = now;
  try {
    const bridge = /** @type {any} */ (globalThis).Capacitor;
    const own = typeof plugin !== 'string' ? plugin : bridge?.isPluginAvailable?.(plugin) === false ? null : bridge?.Plugins?.[plugin]; // a name that is only registered has each method, and refuses later
    if (typeof own?.vibrate !== 'function') return web(pattern);
    own.vibrate({ ms: pattern })?.catch?.(() => {}); // it refuses later: silent, and not a second time by the browser
    return true;
  } catch { return false; }
}
