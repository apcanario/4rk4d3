// RLX haptics (PLAN §2, §6): the only feedback besides pixels. No sound.
// Haptics are always on (there are no settings): tick() vibrates whenever the
// device can. It is the toolkit's engine `haptics`, at most once per 40 ms:
// in the Android app (PLAN §6f) a tick goes to the app's native plugin
// (RlxHaptics.vibrate, no tap-before-vibrate gate), on the web to the browser.

import { buzz } from '../engines/haptics-native.js';
import { nativeHaptics } from './native.js';

/** True when a tick can be sent: the app's native plugin, or navigator.vibrate. */
export function canVibrate() {
  if (nativeHaptics()) return true;
  return typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function';
}

export function tick(ms) {
  return buzz(ms, 0, nativeHaptics());
}
