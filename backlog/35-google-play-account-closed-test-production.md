---
id: 35-google-play-account-closed-test-production
type: code
size: M
state: waiting
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: rlx is in production on Google Play
claim:
waits_for: hikite: its MVP
---

# Google Play: account, closed test, production

All that does not need Pedro is ready (row RLX-9). His steps, in order, are in `docs/play/README.md`. The longest part is the test: 12 testers or more for 14 days.

## For Pedro
Device: laptop, and the phone for one check
App: https://play.google.com/apps/publish/signup
Button: as docs/play/README.md says
Paste: the texts that docs/play/listing.md names
You see: the Play Console with the app rlx
Minutes: 60 (a guess, without the 14 days)

**1 January 2027, where it stands.** There: the account, set up and verified in December (step 1), and all that an agent can do. `android.yml` is green on `main` with the page in the app (run 51858960597). Left: step 2, look that the trader status and the phone check are done; then steps 4 to 7. Pedro, 1 January 2027: the Play Store waits at least until hikiteOS has its MVP. rlx goes first then. Write again `needs_pedro: Do the steps of docs/play/README.md, from step 2?`
