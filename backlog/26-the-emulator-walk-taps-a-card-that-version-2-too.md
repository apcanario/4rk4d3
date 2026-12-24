---
id: 26-the-emulator-walk-taps-a-card-that-version-2-too
type: code
size: S
state: done
blocked_by: []
touches: tools/android-smoke.sh, tools/android-smoke-check.py
needs_pedro:
place:
model:
done_when: node tests/android-smoke.mjs passes
claim:
closed: 2026-12-24
---

# The emulator walk taps a card that version 2 took out

Repair the taps and the judge, and try them without a phone. Entry in docs/CHANGELOG.md.
