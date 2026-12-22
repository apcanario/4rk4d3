#!/bin/sh
# Install the APK on a running emulator, start it, fail on a crash or a blank page. From apcanario/toolkit release/.
#   sh scripts/release/smoke.sh <apk> <app id>
set -eu
APK=$1
APP=$2
OUT=${OUT:-smoke-out}
mkdir -p "$OUT"
HERE=$(dirname "$0")

adb uninstall "$APP" > /dev/null 2>&1 || true   # an old service worker or its cache must not show the last page
adb install "$APK"
# A dialog of the emulator ("Pixel Launcher isn't responding") covers the app and hides a blank page. A crash of the
# app is still in the log.
adb shell settings put global hide_error_dialogs 1
adb shell am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS > /dev/null 2>&1 || true
adb logcat -c
ACTIVITY=$(adb shell cmd package resolve-activity --brief "$APP" | tr -d '\r' | tail -1)
adb shell am start -W -n "$ACTIVITY"

# Wait until the app has the focus and its page has said that it is drawn. A splash screen does neither for the page.
MARKER='release: page ready'
waited=0
focus=""
ready=""
while :; do
  focus=$(adb shell dumpsys window | grep -m1 "mCurrentFocus" || true)
  case "$focus" in *"$APP/"*) focus=yes ;; *) focus=no ;; esac
  adb logcat -d > "$OUT/logcat.txt"
  if grep -q "$MARKER" "$OUT/logcat.txt"; then ready=yes; else ready=no; fi
  if [ "$focus" = yes ] && [ "$ready" = yes ]; then break; fi
  if [ "$waited" -ge "${SMOKE_TIMEOUT:-90}" ]; then break; fi
  sleep 3
  waited=$((waited + 3))
done
sleep "${SMOKE_SETTLE:-5}"
adb logcat -d > "$OUT/logcat.txt"
adb exec-out screencap -p > "$OUT/screen.png"

bad=0
if [ "$focus" != yes ]; then echo "smoke: $APP does not have the focus (a dialog, or it closed)"; bad=1; fi
if [ "$ready" != yes ]; then
  echo "smoke: the page did not say '$MARKER' (add console.log('$MARKER') where the first screen is drawn)"; bad=1
fi
if grep -q "ANR in $APP" "$OUT/logcat.txt"; then echo "smoke: $APP does not respond (ANR)"; bad=1; fi
if ! adb shell pidof "$APP" > /dev/null; then echo "smoke: $APP does not run"; bad=1; fi
if grep -A3 "FATAL EXCEPTION" "$OUT/logcat.txt" | grep -q "Process: $APP"; then echo "smoke: $APP crashed"; bad=1; fi
if grep -E "Capacitor/Console.*(Uncaught|Unable to load)|Unable to open asset URL" "$OUT/logcat.txt"; then
  echo "smoke: the page has an error"; bad=1
fi
if ! python3 "$HERE/release.py" screen "$OUT/screen.png"; then echo "smoke: the page is blank"; bad=1; fi
if [ "$bad" = 1 ]; then grep -E "AndroidRuntime|Capacitor" "$OUT/logcat.txt" | tail -40; exit 1; fi
echo "smoke: OK ($APP starts and shows a page)"
