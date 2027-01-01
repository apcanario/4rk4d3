---
id: 17-tag-v1-is-missing-the-session-s-proxy-refused-ta
type: code
size: S
state: dropped
blocked_by: []
touches:
needs_pedro: Push the tag v1 from your laptop?
place:
model:
done_when: git ls-remote --tags origin v1 shows the tag
claim:
closed: 2027-01-01
---

# Tag v1 is missing: the session's proxy refused tag pushes and

Tag `v1` is missing: the session's proxy refused tag pushes and the GitHub API write. Branch `archive/v1` holds the same commit (`b8209ba`). From a computer: `git fetch origin archive/v1 && git tag -a v1 -m "RLX v1: hub and five games (Bricks, Catch, Putt, Stack, Glide)" b8209ba && git push origin v1`.

Section: Proposed

## For Pedro
Device: laptop
App: terminal, in a clone of apcanario/4rk4d3
Button: Enter
Paste:
```
git fetch origin archive/v1 && git tag -a v1 -m "RLX v1: hub and five games (Bricks, Catch, Putt, Stack, Glide)" b8209ba && git push origin v1
```
You see: a line with [new tag] v1
Minutes: 2

**Dropped, 1 January 2027.** Decision: no tag. The branch `archive/v1` on GitHub holds the same commit, b8209ba (seen today).
