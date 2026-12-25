# rlx: the store listing

Proposals, for Pedro to change. Play Console: **Grow users > Store presence > Store listings**; type, category, tags and contact are in **Store settings** beside it. The texts are files of their own, so that you paste a whole file:

| Field (limit) | English (en-US, default) | Portuguese (pt-PT) |
|---|---|---|
| App name (30) | [title.txt](../../fastlane/metadata/android/en-US/title.txt) | [title.txt](../../fastlane/metadata/android/pt-PT/title.txt) |
| Short description (80) | [short_description.txt](../../fastlane/metadata/android/en-US/short_description.txt) | [short_description.txt](../../fastlane/metadata/android/pt-PT/short_description.txt) |
| Full description (4,000) | [full_description.txt](../../fastlane/metadata/android/en-US/full_description.txt) | [full_description.txt](../../fastlane/metadata/android/pt-PT/full_description.txt) |

They are in `fastlane/`, because `release.yml` reads them there if you turn on its upload one day. `tests/check.py` counts the characters. A longer name that also fits: `rlx: calm one-thumb games`.

- **Type and price:** Game, Free. **Category:** Casual. **Tags:** those that Play offers and that fit (casual, arcade, offline, single player).
- **Contact e-mail:** the developer address, public on the page. **Website** (can stay empty): `https://apcanario.github.io/4rk4d3/`

## Pictures

From the real app, by `npm run play:shots` (a held clock, so the same picture each time). The same for both languages: there is no text in them.

| Picture | File in `docs/play/` | Alt text, English | Alt text, Portuguese |
|---|---|---|---|
| Icon 512 x 512 | `ic-play-512.png` | | |
| Feature graphic 1024 x 500 | `feature-graphic-1024x500.jpg` | Sunset over the sea with the two game cards, Bricks and Pool | Pôr do sol no mar com os dois jogos, Tijolos e Bilhar |
| Phone 1 | `screenshots/1-hub.png` | The home screen: two game cards under a sunset | O ecrã inicial: dois jogos sob um pôr do sol |
| Phone 2 | `screenshots/2-bricks.png` | Bricks: a paddle, a ball and rows of bricks over the sea | Tijolos: uma barra, uma bola e filas de tijolos sobre o mar |
| Phone 3 | `screenshots/3-pool.png` | Pool: a dotted line shows where the shot goes | Bilhar: uma linha de pontos mostra a direção da tacada |
| Phone 4 | `screenshots/4-bricks-dark.png` | Bricks in dark mode, with stars and a moon | Tijolos no modo escuro, com estrelas e lua |
| Phone 5 | `screenshots/5-pool-dark.png` | Pool in dark mode, taking aim after some shots | Bilhar no modo escuro, a apontar depois de algumas tacadas |

Not claimed, on purpose: no effect on health or mood, no "best", nothing about price.
