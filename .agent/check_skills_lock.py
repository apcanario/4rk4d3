#!/usr/bin/env python3
"""CI drift check without the vault. The lock holds hashes of the vault's source files, and the copies are transformed
(generated comment, frontmatter), so a copy cannot be hashed against it here. This checks what CI can see: every locked
skill has its SKILL.md in .claude/skills and .agents/skills, and no skill folder is missing from the lock.
Content drift is checked by `sync_skills.py check` in the vault's weekly refresh. Step D1, 2026-12-21."""
import json, sys
from pathlib import Path

locked = set(json.loads(Path(".agent/skills.lock").read_text(encoding="utf-8")).get("skills", {}))
bad = []
for root in (".claude/skills", ".agents/skills"):
    have = {p.name for p in Path(root).iterdir() if p.is_dir()} if Path(root).is_dir() else set()
    bad += [f"{root}/{n}: missing" for n in sorted(locked - have)]
    bad += [f"{root}/{n}: not in the lock" for n in sorted(have - locked)]
print("\n".join(bad) if bad else f"OK: {len(locked)} skill(s) match the lock")
sys.exit(1 if bad else 0)
