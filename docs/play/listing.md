# rlx: the store listing

Proposals, for Pedro to change. Play Console: **Grow users > Store presence > Store listings**; type, category, tags and contact are in **Store settings** beside it. The texts are files of their own, so that you paste a whole file:

| Field (limit) | English (en-US, default) | Portuguese (pt-PT) |
|---|---|---|
| App name (30) | [title.txt](../../fastlane/metadata/android/en-US/title.txt) | [title.txt](../../fastlane/metadata/android/pt-PT/title.txt) |
| Short description (80) | [short_description.txt](../../fastlane/metadata/android/en-US/short_description.txt) | [short_description.txt](../../fastlane/metadata/android/pt-PT/short_description.txt) |
| Full description (4,000) | [full_description.txt](../../fastlane/metadata/android/en-US/full_description.txt) | [full_description.txt](../../fastlane/metadata/android/pt-PT/full_description.txt) |

**The name on Google Play: `ks rlx`,** small letters, as the installed app is called. Pedro types it at the upload; `title.txt` still says `rlx`: change it in both languages before you turn on the upload of `release.yml`.

They are in `fastlane/`, because `release.yml` reads them there if you turn on its upload one day. `tests/check.py` counts the characters. A longer name that also fits: `ks rlx: calm one-thumb games`.

- **Type and price:** Game, Free. **Category:** Casual. **Tags:** those that Play offers and that fit (casual, arcade, offline, single player).
- **Contact e-mail:** the developer address, public on the page. **Website** (can stay empty): `https://apcanario.github.io/4rk4d3/`

## Pictures

All made by `npm run play:shots`: the icon and the feature graphic from `design/icon.svg`, the screenshots from the real app (a held clock, so the same picture each time) in a frame with a caption. Each caption stands word for word in the English text above ("Calm one-thumb games" in the short description, the others in the full one); the set is the same for both languages.

| Picture | File in `docs/play/` | Caption in the picture | Alt text, English | Alt text, Portuguese |
|---|---|---|---|---|
| Icon 512 x 512 | `ic-play-512.png` | | | |
| Feature graphic 1024 x 500 | `feature-graphic-1024x500.png` | | The letters rlx and one green circle on a dark ground | As letras rlx e um círculo verde sobre um fundo escuro |
| Phone 1 | `screenshots/1-hub.png` | Calm one-thumb games | The home screen: two game cards under a sunset | O ecrã inicial: dois jogos sob um pôr do sol |
| Phone 2 | `screenshots/2-bricks.png` | The wall never ends | Bricks: a paddle, a ball and rows of bricks over the sea | Tijolos: uma barra, uma bola e filas de tijolos sobre o mar |
| Phone 3 | `screenshots/3-pool.png` | Pull back | Pool: a dotted line shows where the shot goes | Bilhar: uma linha de pontos mostra a direção da tacada |
| Phone 4 | `screenshots/4-bricks-dark.png` | Light or dark mode | Bricks in dark mode, with stars and a moon | Tijolos no modo escuro, com estrelas e lua |
| Phone 5 | `screenshots/5-pool-dark.png` | Pot any ball | Pool in dark mode, taking aim after some shots | Bilhar no modo escuro, a apontar depois de algumas tacadas |

Not claimed, on purpose: no effect on health or mood, no "best", nothing about price.
