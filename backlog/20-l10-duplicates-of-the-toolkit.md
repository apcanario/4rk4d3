---
id: 20-l10-duplicates-of-the-toolkit
type: code
size: S
state: waiting
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: the duplicated tools are removed, and the checks pass
claim:
waits_for: toolkit: the media kit draws from code, seeds Math.random, and checks delta E and edges
---

# L10 (duplicates of the toolkit)

L10 (duplicates of the toolkit): `tools/make-icons.py` with `tools/rlx_art.py`, `tools/social-teaser-*.py` with `tools/rlx_font.py`, and `tests/contrast.mjs` stay. The media kit cannot draw from code, and `tokens/contrast.py` has no delta E or edge rule. The kit also has no init script to seed `Math.random`, so Pool's screenshot differs between runs. Remove each when the kit can do its work.

Section: Proposed
