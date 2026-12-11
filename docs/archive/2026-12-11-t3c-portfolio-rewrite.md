# T3c: rlx's portfolio/ folder rewritten to the tone

11 Dec 2026. Row T3c (Bundle 17) of `apcanario/portfolio`, run in this repo. Fable 5.2, one design chat in Pedro's Learning Project (the chat that did T3a in groovebox), no agents. The folder before: `2026-12-11-portfolio-before-t3c/`.

Read: portfolio `docs/CASE-PROMPT.md`, `docs/TONE.md`, `docs/CONTRACT.md`, `docs/NARRATIVE.md` (b1034be); here README, `docs/BACKLOG.md`, `docs/V2.md` (head), `docs/CHANGELOG.md` (6 Dec to 27 Nov in full, the case study notes of 26 Nov, the rest by heading), `portfolio/` in full.

## Result

Portfolio `tools/check.py` on the folder: 0 errors, 0 warnings. Words: why 44, result 30, use 63, learned 30, next 17; calls 35, 23, 45, 32; changes 47, 34, 38; `case.md` 133; six shots. This repo's checks: `tests/check.py` 0 failures; the four Node tests pass.

## The story now

- Calls: Nothing on screen but the game (key); Android only (key); I asked what the research says (key); One value for thumb travel.
- Changes of course: The AI adds, I subtracted; A dark first screen; Five games became two.
- `use`: Pedro's words of 11 Dec 2026.

## Words removed (all in the archive folder)

- `summary` "Built five in two days with AI agents, then cut to two when I saw I was overthinking it." became the result line.
- `[role].me` lost "Product owner and designer." (the same opening as groovebox and rstr; TONE rule 8). `[role].state` removed.
- `[outcome]`: `evidence` and `not_measured` removed; `result` "A game I open instead of a feed. It installs, runs and plays well on my phone." rewritten to what the two games are; `next` no longer says "ten open phone checks".
- `[[timeline]]` (11), `[[orchestration]]` (3), `[[evidence]]` (3) removed. `[[checks]]` kept.
- Ten decisions with verdict, tradeoff, evidence and insight became four calls. Off the page: A bundled app, not a website wrapper; The design chat never touches the repo (now a sentence of How it was built); Five games before one was lived with (now a change of course); An unattended loop with no stop rule; Store work before the store account; v2 dropped the reviewer (now one sentence).
- `case.md`: 1,322 words in seven sections became 133. Gone: Problem and its quote; the Strategy bullets; the research table; the Leadership table of feel reports; Where it went wrong (six bullets and the "mine to pay in token usage" quote).
- Diagrams `ia`, `feature-gate`, `tuning`. Shots `teaser`, `v1-catch`, `v1-putt`, `v1-stack`.

## What the record contradicts or does not hold

1. The old `result` and `not_measured` said nothing of v2 is confirmed on a phone. Pedro's use line of 11 Dec says he plays it. No feel report on v2 is in this repo; the backlog's phone checks are still listed.
2. "If I lift my finger, the game pauses": Pedro's words. The changelog has pausing in Bricks (26 Nov, item 5); nothing here says how Pool behaves on a lifted finger.
3. The passage reads as if the research led to the cuts; the changelog has Pedro making the cuts himself (noted by the reviewer of 30 Nov). Left as agreed.
4. `[shows].delivery` and `.planning` describe v1 (five games, a store listing that is now stale). Kept for the home's tiles.

## Portfolio habits that quote this folder

F quotes `decisions[1].insight`: the sentence is now in `decisions[0].text`, word for word. G quotes `checks[1].what`: unchanged. H quotes `decisions[7].insight` ("Any agent loop on a paid resource..."): no longer a field; it is a process lesson, listed in `portfolio/notes.md` for `site.toml` `[[lessons]]`.
