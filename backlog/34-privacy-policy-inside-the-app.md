---
id: 34-privacy-policy-inside-the-app
type: code
size: S
state: done
blocked_by: []
touches: android-app/
needs_pedro: May rlx get a shortcut "Privacy policy" on a long press of its icon? The games stay without text.
place:
model:
done_when: Pedro's answer is in this file, and with a yes the emulator run shows the page
claim:
closed: 2026-12-25
---

# Privacy policy inside the app

Google Play, User Data policy, read on 2026-12-25 (answer 10144311): "All apps must post a privacy policy link in the designated field within Play Console, and a privacy policy link or text within the app itself." Answer 9859455 says it for an app that collects nothing: also then, inside the app. rlx has none, and a hard rule of the README is that there is no text.

Proposal: a static Android shortcut on the launcher icon, which opens the page as a file inside the app. The hub and the games do not change, and no internet permission is needed. Not known: if Google takes a shortcut as "within the app". The other choice: upload without it and wait for what Google says.

Pedro, 25 December 2026: yes. Built on the same day: `PrivacyActivity`, `res/xml/shortcuts.xml`, the words in `res/values/privacy.xml` and `res/values-pt/privacy.xml`, a placeholder of his text. If Google does not count the long press as "inside the app", the next step is a small icon in the hub.
