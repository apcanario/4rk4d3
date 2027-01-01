---
id: 22-release-signing-secrets
type: code
size: S
state: waiting
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: the four ANDROID_ secrets exist in the repo
claim:
waits_for: hikite: its MVP, then row 35 here
---

# Release signing: the same key under four new secret names

`.github/workflows/release.yml` reads `ANDROID_*` secrets; `android.yml` reads `RLX_*`. GitHub cannot rename a secret: add four new ones, with the same values, from your password manager (`docs/PLAY.md`, step 3). Keep the `RLX_*` ones: `android.yml` still uses them.

Exact renaming: `RLX_KEYSTORE_B64` to `ANDROID_KEYSTORE_B64`; `RLX_KEYSTORE_PASSWORD` to `ANDROID_KEYSTORE_PASSWORD`; `RLX_KEY_ALIAS` to `ANDROID_KEY_ALIAS`; `RLX_KEY_PASSWORD` to `ANDROID_KEY_PASSWORD`.

## For Pedro
Device: laptop
App: GitHub, apcanario/4rk4d3, Settings, Secrets and variables, Actions
Button: New repository secret (four times)
Paste: names ANDROID_KEYSTORE_B64, ANDROID_KEYSTORE_PASSWORD, ANDROID_KEY_ALIAS, ANDROID_KEY_PASSWORD; values from your password manager
You see: four new ANDROID_ names in the list
Minutes: 5

Not needed for the first upload to Google Play: `android.yml` signs with the `RLX_` names (`docs/play/README.md`, step 3). It is needed for a release pull request.

**1 January 2027.** Pedro, 1 January 2027: the Play Store waits at least until hikiteOS has its MVP. So this waits with row 35. Then write again `needs_pedro: Add the four ANDROID_ signing secrets (same values as RLX_)?`
