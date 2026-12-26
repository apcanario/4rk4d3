# rlx on Google Play: Pedro's steps

In order. The forms are ready: `listing.md`, `data-safety.md`, `content-rating.md`. The test phase alone takes 14 days or more.

**Privacy policy inside the app** (row 34, your yes of 25 December). Google asks for it from every app. A long press on the icon shows "Privacy policy", which opens a short page in the app, in English or Portuguese. The words are a placeholder: change them in `android-app/android/app/src/main/res/values/privacy.xml` and `values-pt/`. Google may not count a long press as "inside the app". If it refuses the app for that, the next step is a small icon in the hub.

1. **Account.** Open `https://play.google.com/apps/publish/signup`. Type: **personal**. It costs US$25, one time, by card (no prepaid card). It asks for your legal name and address, a contact e-mail and phone, a developer name, a developer e-mail, and an official identity document. **Public on Google Play:** your legal name, your country, the developer name (`apcanario`, for example; you can change it) and the developer e-mail, so choose that e-mail with care.
2. **Two checks in the account.** *Manage account > Account details > About you*: trader or non-trader, shown to people in Europe. Google says that a personal hobby is unlikely to be a trader; it is your own declaration. *Home > Verify that you have access to an Android mobile device > View details*: scan the code with your phone, sign in to the Play Console app, **Verify**.
3. **Upload key: nothing to do.** It exists: the `RLX_` secrets are in the repo and each build of `main` signs with it. Only look that the key and its passwords are in your password manager.
4. **The file to upload.** GitHub, *Actions > android > Run workflow*, branch `main`. Wait until `build` and both `smoke` jobs are green: that is rlx on Android 15 and 16, which no session could run here. At the bottom of the run, install **rlx-debug-apk** on your phone, press long on the icon and open the page once; then download **rlx-release-aab** and unzip it: `app-release.aab`.
5. **Create the app.** *Create app*: name `ks rlx`, package `io.github.apcanario.rlx` (it can never change), language English (United States), **Game**, **Free**, your e-mail, accept the declarations and Play App Signing. Then:
   - *Grow users > Store presence > Store listings*: paste the texts and add the pictures of `listing.md`; add the translation Portuguese (Portugal).
   - *Grow users > Store presence > Store settings*: category Casual, tags, contact e-mail (public).
   - *Monitor and improve > Policy and programs > App content*: the answers of `data-safety.md`, then `content-rating.md`.
6. **Closed test.** A new personal account must have **12 testers or more, opted in for 14 days without a break**. Ask 15, for one who leaves starts again at zero. *Test and release > Testing > Closed testing > Manage track*:
   - *Testers > Create email list*: paste their Google addresses, with commas; *Save changes*, *Create*. **Tick the list** in the table, or nobody gets in. Add your e-mail for feedback, **copy the link**, *Save changes*.
   - Choose the countries, with that of each tester. *Create new release > Upload* `app-release.aab` *> Next*, then send it for review on *Publishing overview*. Google says up to 7 days, or longer.
   - When Google has approved it and the link opens (some hours more), send it. The 14 days begin when the twelfth tester is in: `rlx is my small game for Android. Open this link on your phone, tap "Become a tester", install it from Google Play, and please stay in for 14 days: LINK. Tell me what felt wrong.` Write down what they say: step 7 asks for it.
7. **Production.** After the 14 days: *Dashboard > Apply for production*. It asks about the test, the app and why it is ready. After Google's yes: *Test and release > Production > Create new release > Add from library*, and send it for review.

**Later updates:** the newest `rlx-release-aab`, a new release on the same track. Its number goes up by itself (`docs/PLAY.md`, section 4).

## What I know, and from where
Read on 25 December 2026 in Google's Play Console Help (`support.google.com/googleplay/android-developer/answer/` + number): account and fee 6112435; what is asked and shown 13628312; trader 17594752; phone check 14316361; testers 14151465 and 9845334; create an app 9859152; release 9859348; privacy policy in the app 10144311 and 9859455; category and tags 9859673; data safety 10787469; age 9867159; pictures 9866151; new apps must target Android 16 (API 36), rlx does, 11926878. From `developer.android.com`: portrait on large screens (Android 16 behaviour changes) and WebView diagnostics.

**Not checked:** the screens of the Console itself (a button can have another name; the words "Become a tester" are from memory), the questions of the rating form, the price in euros with tax, how Google judges the long press, the signed bundle from the inside (this machine may not fetch it; GitHub shows it as 2.8 MB), any real phone.
