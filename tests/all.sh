#!/bin/sh
# Every check of this repo (README "Checks"): commands.check of the profile and the one step of the gate.
set -eu
cd "$(dirname "$0")/.."
# A CI runner has the Python package (requirements.txt) and no browser for it yet.
if [ "${CI:-}" = true ]; then python3 -m playwright install --with-deps chromium; fi
node tools/tokens.mjs design/tokens.json shared/tokens.css
node tests/tokens.test.mjs
node tests/bricks-sim.mjs
node tests/pool-sim.mjs
node tests/contrast.mjs
node tests/haptics-native.mjs
node tests/types.test.mjs
node tests/taken.mjs engines
node tests/engines.test.mjs
node tests/android-smoke.mjs
python3 tests/check.py
node tests/front/front.mjs
