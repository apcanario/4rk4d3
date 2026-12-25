---
id: 32-take-the-engines-of-the-toolkit-again-when-they
type: code
size: S
state: done
blocked_by: []
touches: engines/
needs_pedro:
place:
model:
done_when: the lock names the new commit, and sh tests/all.sh passes
claim:
closed: 2026-12-25
waits_for:
---

# Take the engines of the toolkit again when they change

On 2026-12-25 the four engines in main (5acf2535) are the same as the copy here (81103dd), so there is nothing to take yet.

Steps, when that changes:
1. Clone apcanario/toolkit, newest main. `git diff 81103dd HEAD -- engines/`: read what changed in the four files and the licence. No change: close this row.
2. `python3 <toolkit>/ui/take.py --into engines`. It writes the files and `engines/lock.json`; no file there is edited by hand.
3. `node tests/taken.mjs engines`, `node tests/engines.test.mjs`, `node tests/types.test.mjs`.
4. A new file in `engines/`: add it to `FILES` of `sw.js`, and to the `modulepreload` lines of each page that loads it (the part `static` of `tests/check.py` says which).
5. `npm run front`. Equal: done. Different: read each run that differs; only a wanted change makes the record again (`tests/front/README.md`).
6. `npm run front -- plant`: each planted fault is found.
7. `tools/bump-sw-version.sh`, `sh tests/all.sh`, the changelog.

Done on 2026-12-25 (RLX-6): taken at fd3a7d7. Between 81103dd and that commit only the engine `storage` changed, and rlx does not use it. The four engines and the licence are the same to the byte, so only the commit in `engines/lock.json` is new. Step 4: no new file. Step 7: no new cache name, for no shipped file changed. The numbers are in docs/CHANGELOG.md.
