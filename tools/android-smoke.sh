#!/bin/bash
# rlx app smoke test on an emulator (docs/PLAY.md, section 5; run by .github/workflows/android.yml):
# install the debug APK, open the hub, tap the Pool card, pull and let go (a shot, with
# native vibrations), back to the hub, the Bricks card, back, back out of the app. BACK is key (the
# back key, KEYCODE_BACK; the default) or gesture (row X36: gesture navigation
# switched on and a swipe in from the left edge, the predictive back path of
# Android 16 for an app targeting API 36). Screenshots,
# logcat and the vibrator log go to the output folder; tools/android-smoke-check.py
# judges them. tests/android-smoke.mjs runs both without an emulator. Not part of the app.
set -u
APK=${1:?apk}
OUT=${2:?out}
BACK=${3:-key}
case "$BACK" in key|gesture) ;; *) echo "BACK must be key or gesture, not $BACK" >&2; exit 2 ;; esac
PKG=io.github.apcanario.rlx
mkdir -p "$OUT"
shot() { adb exec-out screencap -p > "$OUT/$1.png"; }
resumed() { adb shell dumpsys activity activities | grep -E "mResumedActivity|topResumedActivity" | head -1 | tr -d '\r'; }

# The emulator's own dialogs would sit over the app and take the taps: Android's one-time
# "Viewing full screen" note for immersive apps, and "isn't responding" dialogs of a launcher
# still settling after boot. Neither is part of the app.
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell settings put global hide_error_dialogs 1
adb shell input keyevent KEYCODE_HOME
sleep 20
if [ "$BACK" = gesture ]; then
  adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.gestural
  sleep 5
fi
adb shell wm size > "$OUT/wm-size.txt"
adb shell wm density >> "$OUT/wm-size.txt"
echo "sdk $(adb shell getprop ro.build.version.sdk | tr -d '\r'), back by $BACK, navigation mode $(adb shell settings get secure navigation_mode | tr -d '\r')" > "$OUT/back-mode.txt"
cat "$OUT/back-mode.txt"
adb install -r "$APK" || exit 1
adb logcat -c
adb shell am start -W -n $PKG/.MainActivity > "$OUT/start.txt"
sleep 15
shot 1-hub
echo "after start: $(resumed)" > "$OUT/activity.txt"

# Card centres for a 1080 x 2400 screen (hub/cards.js), good for scale 8 (1080 px wide) and
# scale 7 (a WebView that is one pixel short). Scaled if the screen differs.
read W H < <(adb shell wm size | tail -1 | sed 's/.*: //; s/x/ /' | tr -d '\r')
sx() { echo $(( $1 * W / 1080 )); }
sy() { echo $(( $1 * H / 2400 )); }
# Back: the key, or a 300 ms swipe from 2 px in at the left edge to 40 percent across, at mid-height
# (Android's back gesture; the games ignore a touch that begins in the 24 CSS px side band).
back() {
  if [ "$BACK" = gesture ]; then adb shell input swipe 2 $(( H / 2 )) $(( W * 2 / 5 )) $(( H / 2 )) 300
  else adb shell input keyevent KEYCODE_BACK; fi
}
adb shell input tap $(sx 780) $(sy 1990) # the Pool card
sleep 4
shot 2-pool
adb shell input swipe $(sx 540) $(sy 1300) $(sx 560) $(sy 1700) 400 # pull down past full power, a little to the right: the cue ball goes up into the rack
sleep 1
shot 3-pool-shot
adb shell dumpsys vibrator_manager > "$OUT/vibrator.txt" 2>&1
echo "in game: $(resumed)" >> "$OUT/activity.txt"

back
sleep 3
shot 4-hub-after-back
echo "after one back: $(resumed)" >> "$OUT/activity.txt"

adb shell input tap $(sx 300) $(sy 1990) # the Bricks card
sleep 4
shot 5-bricks
back
sleep 3
shot 6-hub-after-back
echo "after bricks and back: $(resumed)" >> "$OUT/activity.txt"

back
sleep 3
shot 7-after-second-back
echo "after back at the hub: $(resumed)" >> "$OUT/activity.txt"

adb logcat -d > "$OUT/logcat.txt"
cat "$OUT/activity.txt"
python3 tools/android-smoke-check.py "$OUT"
