# rlx: App content answers (data safety, ads, target age)

Play Console: **Monitor and improve > Policy and programs > App content**. Answer in this order: Google asks for the first three before the target age.

| Form | Answer |
|---|---|
| Privacy policy | `https://apcanario.github.io/4rk4d3/privacy-policy.html` |
| Ads | **No**, my app does not contain ads |
| App access | **All functionality is available** without special access (no login) |
| Content rating | see `content-rating.md` |
| Target audience and content | **18 and over** only (proposal, see below) |
| Data safety: does the app collect or share any of the required user data types? | **No**. Play then asks no more about data. If it does ask: nothing is sent, so nothing is encrypted in transit; nothing is kept, so there is nothing to delete |
| Advertising ID | **No** |
| Government app | **No** |
| Financial features | **None** of these |
| Health | **None** of these |
| News app, if asked | **No** |

**Target age.** rlx was made for an adult who wants a break from a feed. Each age group under 18 that you add brings rules: with a group under 13, the Families policy. The age group is not the content rating: the rating stays "for everyone". The store pictures are pixel art, so if Google asks whether the listing can appeal to children, the honest answer is that it can, by its look, and that the app has no ads, purchases, links or data. Google also says that it may reject an app that is not for children when its listing looks as if it were (youthful animation is its example); then the answer is another picture, not another age. Leave **Restrict Minor Access** without a tick: it would shut out everyone under 18. The other choice is 13 and over.

## The proof, from the code (25 December 2026)

| Claim | How it was checked |
|---|---|
| Nothing can be sent | `AndroidManifest.xml` asks for `VIBRATE` only and removes `INTERNET` and `ACCESS_NETWORK_STATE`. `android.yml` reads the permissions of the debug app, built from the same manifest as the bundle, and stops on any other one: run 31 of 25 December passed |
| No request in the code | A search of `index.html`, `hub/`, `shared/`, `engines/` and `games/` for each way to make one (`fetch`, `XMLHttpRequest`, `sendBeacon`, `WebSocket`, `EventSource`, `RTCPeer`, an address with http): none. `sw.js` has `fetch`, only for files of the same site, and it is not in the app |
| No request in play | `npm run play:walk`: the files of the app, no network from the first start, ten minutes: each request was for a file of the app |
| Nothing is stored | The only code that touches storage is `clearStored` in `shared/pixel.js`, and it only removes. Before each way back out of a game, and after the ten minutes: no storage, cookie, database or cache |
| No tracker, no ad code | Five direct parts: Capacitor 8.6.3 and the AndroidX libraries `appcompat`, `coordinatorlayout`, `core-splashscreen` and `webkit`, with what they bring. No analytics, crash, login or ad library |
| What Capacitor keeps | Its own settings on the phone: a version number, the folder of its files, the state of permissions. Its web and cookie plugins are off. Nothing about a person |
| The WebView | Android's WebView can send diagnostic data to Google if the owner of the phone agreed. The app says no (`MetricsOptOut` in the manifest) |
| No backup | `allowBackup` is false |

A second look belongs here each time a library or a permission is added.
