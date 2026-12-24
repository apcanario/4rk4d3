// RLX haptics (PLAN §2, §6): the only feedback besides pixels. No sound.
// Haptics are always on (there are no settings): tick() vibrates whenever the
// device can, at most once per 40 ms. On the web that is the toolkit's engine
// `haptics`. In the Android app (PLAN §6f) a tick goes to the app's native
// plugin (RlxHaptics.vibrate, no tap-before-vibrate gate): the engine has no
// file for a native bridge, so that way and its 40 ms stay here.

import { buzz } from '../engines/haptics.js';
import { nativeHaptics } from './native.js';

export const MIN_GAP_MS = 40;

let last = -Infinity; // the last tick that went to the plugin

/** True when a tick can be sent: the app's native plugin, or navigator.vibrate. */
export function canVibrate() {
  if (nativeHaptics()) return true;
  return typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function';
}

export function tick(ms) {
  const plugin = nativeHaptics();
  if (!plugin) return buzz(ms, MIN_GAP_MS);
  const now = performance.now();
  if (now - last < MIN_GAP_MS) return false;
  last = now;
  try {
    const p = plugin.vibrate({ ms });
    if (p && typeof p.catch === 'function') p.catch(() => {});
    return true;
  } catch (err) {
    return false;
  }
}
