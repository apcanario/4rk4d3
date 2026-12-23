---
id: 23-ruleset-on-main
type: code
size: S
state: done
blocked_by: []
touches:
needs_pedro: Run the ruleset script for 4rk4d3 after the merge?
place:
model:
done_when: a direct push to main is refused
claim:
closed: 2026-12-23
---

# Make the checks gate and guard required on main

After the merge of the pipeline pull request. Without it the two checks report and block nothing.

## For Pedro
Device: laptop
App: terminal, in a clone of apcanario/toolkit (newest main)
Button: Enter
Paste:
```
sh guard/ruleset.sh --apply 4rk4d3
```
You see: the script ends with no error
Minutes: 3

Done 2026-12-23: the ruleset `guard-main` is active on `main` (read from the GitHub API). A pull request, `gate` and `guard` are required. No direct push was tried.
