#!/usr/bin/env python3
"""Lean test gate: from the files changed since a base ref, run only what those files can break.

    gate.py plan --base <ref>          print the plan as JSON (nothing is run)
    gate.py run --base <ref>           run the plan; write .gate/ledger.json; exit 1 if anything failed
    gate.py run --full                 every part, the full unit suite, the full seed tier (the nightly run)

The tier: every step of the row gate runs with GATE_TIER=small, of the full run with GATE_TIER=full. A test or smoke
check that loops over seeds or cases uses its small count when GATE_TIER is "small", else its full count; a check
that asserts a share (a percentage over many seeds) runs only at full. A repo with no such loop ignores it.
    gate.py run --full --part <name>   one part of the full run (a CI matrix cell)

Options: --repo <dir> (default: the current folder), --config <file> (default: <repo>/.agent/gate.toml),
--fresh (ignore the ledger).

Config: .agent/gate.toml, see gate/README.md and gate/adopt/. Standard library only (Python 3.11+).
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import tomllib

LEDGER = os.path.join(".gate", "ledger.json")
UNIT = "unit"
TYPECHECK = "typecheck"
TIER = "GATE_TIER"


# ---------------------------------------------------------------- globs

def glob_re(pattern: str) -> re.Pattern:
    """A path glob as a regex: `**/` is zero or more folders, `**` anything, `*` and `?` stay inside one folder."""
    out, i = [], 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif c == "*":
            out.append("[^/]*")
            i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    return re.compile("".join(out) + r"\Z")


def matches(path: str, globs) -> bool:
    return any(glob_re(g).match(path) for g in globs or [])


# ---------------------------------------------------------------- config

COMMANDS = (("unit", "typecheck"), ("unit", "related"), ("unit", "full"), ("smoke", "build"), ("smoke", "command"))
SHELL = set("&|;<>()")


def shell_words(cmd: str) -> list:
    """The words of a command that only a shell reads: `&&`, `||`, `|`, `;`, `>`. A quoted one is an argument."""
    shlex.split(cmd)                                   # an open quote is an error here
    lex = shlex.shlex(cmd, posix=False, punctuation_chars=True)     # not posix: a quoted word keeps its quotes
    lex.whitespace_split = True
    return [w for w in lex if w and set(w) <= SHELL]


def one_program(cfg: dict) -> None:
    """gate.py starts one program per step, with no shell: `a && b` would run `a` alone and pass."""
    for table, key in COMMANDS:
        cmd = cfg.get(table, {}).get(key)
        if cmd is None:
            continue
        if not isinstance(cmd, str) or not cmd.strip():
            raise SystemExit(f"gate.toml: {table}.{key} must be one command, as text")
        try:
            words = shell_words(cmd)
        except ValueError as e:
            raise SystemExit(f"gate.toml: {table}.{key} cannot be read ({e}): {cmd}") from e
        if words:
            raise SystemExit(f"gate.toml: {table}.{key} has `{words[0]}`: {cmd}\n"
                             "    gate.py starts one program and no shell, so the rest would not run. Name one program: "
                             "a script of the repo that runs each step (`npm test`, `sh tools/check.sh`).")


def load_config(path: str) -> dict:
    with open(path, "rb") as fh:
        cfg = tomllib.load(fh)
    one_program(cfg)
    gate = cfg.setdefault("gate", {})
    for key in ("docs", "force", "source", "shared"):
        gate.setdefault(key, [])
    cfg.setdefault("unit", {})
    smoke = cfg.setdefault("smoke", {})
    smoke.setdefault("parts", [])
    smoke.setdefault("map", {})
    smoke.setdefault("default", [])
    smoke.setdefault("default_for", [])
    smoke.setdefault("timeout_minutes", 35)
    cfg.setdefault("seed", {}).setdefault("small", {})
    q = cfg.setdefault("quarantine", {})
    q.setdefault("parts", [])
    q.setdefault("tests", [])
    cfg["unit"].setdefault("slow", [])
    unknown = [p for globs_parts in smoke["map"].values() for p in globs_parts if p not in smoke["parts"]]
    unknown += [p for p in smoke["default"] + q["parts"] if p not in smoke["parts"]]
    if unknown:
        raise SystemExit(f"gate.toml names parts that are not in smoke.parts: {sorted(set(unknown))}")
    return cfg


# ---------------------------------------------------------------- git

def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def changed_files(repo: str, base: str) -> list:
    """Files that differ between <base> and the working tree, staged or not, plus untracked files."""
    got = git(repo, "diff", "--name-only", "--no-renames", base).splitlines()
    got += git(repo, "ls-files", "--others", "--exclude-standard").splitlines()
    return sorted({f for f in got if f})


def repo_files(repo: str) -> list:
    return sorted(set(git(repo, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()))


# ---------------------------------------------------------------- plan

def make_plan(cfg: dict, changed: list, full: bool = False, only_part: str | None = None) -> dict:
    g, smoke, unit, q = cfg["gate"], cfg["smoke"], cfg["unit"], cfg["quarantine"]
    plan = {"changed": changed, "kind": None, "typecheck": None, "unit": None, "parts": [],
            "quarantined": [], "seed": {}, "build": None, "reasons": {}, "unlisted": []}
    if full:
        plan["kind"] = "full"
        parts = [only_part] if only_part else list(smoke["parts"])
        if only_part and only_part not in smoke["parts"]:
            raise SystemExit(f"no part {only_part} in smoke.parts")
        plan["reasons"] = {p: ["--full"] for p in parts}
        plan["seed"] = {TIER: "full"}
        if not only_part:
            plan["typecheck"] = unit.get("typecheck")
            plan["unit"] = unit.get("full")
    else:
        by_path = unit.get("map", {})
        mapped = list(by_path) + list(smoke["map"])
        code = [f for f in changed if not matches(f, g["docs"]) or matches(f, mapped)]
        if not code:
            plan["kind"] = "nothing"
            return plan
        forced = [f for f in code if matches(f, g["force"])]
        # a file in no list: nobody said what it can break, so it never plans "nothing"
        known = g["source"] + g["shared"] + g["force"] + mapped + smoke["default_for"]
        loose = plan["unlisted"] = [f for f in code if not matches(f, known)]
        reasons: dict = {}
        if forced:
            plan["kind"] = "force"
            for p in smoke["parts"]:
                reasons[p] = ["force: " + ", ".join(forced)]
            plan["unit"] = unit.get("full")
        else:
            plan["kind"] = "related"
            for f in code:
                globs = [glob for glob in smoke["map"] if matches(f, [glob])]
                hit = [p for glob in globs for p in smoke["map"][glob]]
                if not globs and matches(f, smoke["default_for"]):
                    hit = list(smoke["default"])
                for p in hit:
                    reasons.setdefault(p, []).append(f)
            # vitest related follows static imports only; a test that reads a file by path is named in unit.map
            src = [f for f in code if matches(f, g["source"])]
            src += sorted({t for f in code for glob, ts in by_path.items() if matches(f, [glob]) for t in ts} - set(src))
            if src and unit.get("related"):
                plan["unit"] = unit["related"] + " " + " ".join(shlex.quote(f) for f in src)
            if loose:      # the full unit suite, and the default parts; a repo that names no default runs every part
                plan["kind"] = "unlisted"
                plan["unit"] = unit.get("full")
                for p in smoke["default"] or smoke["parts"]:
                    reasons.setdefault(p, []).append("not listed: " + ", ".join(loose))
        if loose or any(matches(f, g["source"] + g["force"]) for f in code):
            plan["typecheck"] = unit.get("typecheck")
        parts = [p for p in smoke["parts"] if p in reasons]
        plan["reasons"] = {p: reasons[p] for p in parts}
        plan["seed"] = {TIER: "small", **cfg["seed"]["small"]}
    # quarantine: left out of the row gate, named in the plan; the full run still runs it
    held = [] if full else q["parts"]
    plan["quarantined"] = [p for p in parts if p in held]
    plan["parts"] = [p for p in parts if p not in held]
    # slow tests not yet on GATE_TIER, and quarantined tests: left out of the row gate, run in the full run
    if plan["unit"] and not full:
        plan["unit"] += "".join(" --exclude " + shlex.quote(t) for t in unit["slow"] + q["tests"])
    if plan["parts"]:
        plan["build"] = smoke.get("build")
    if not (plan["parts"] or plan["unit"] or plan["typecheck"]):
        plan["kind"] = "nothing"
        if not full:       # listed only in gate.shared: it changes each fingerprint but starts no step
            plan["shared_only"] = [f for f in code if matches(f, g["shared"])]
    return plan


# ---------------------------------------------------------------- fingerprints and ledger

def fingerprint(repo: str, files: list, globs: list, salt: str) -> str:
    h = hashlib.sha256(salt.encode() + b"\0")
    for f in files:
        if matches(f, globs):
            path = os.path.join(repo, f)
            if os.path.isfile(path):
                with open(path, "rb") as fh:
                    h.update(f.encode() + b"\0" + hashlib.sha256(fh.read()).digest())
    return h.hexdigest()


def part_globs(cfg: dict, part: str) -> list:
    own = [glob for glob, ps in cfg["smoke"]["map"].items() if part in ps]
    return own + cfg["gate"]["shared"] + cfg["gate"]["source"] + cfg["gate"]["force"]


def read_ledger(repo: str) -> dict:
    try:
        with open(os.path.join(repo, LEDGER)) as fh:
            got = json.load(fh)
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def write_ledger(repo: str, ledger: dict) -> None:
    os.makedirs(os.path.join(repo, ".gate"), exist_ok=True)
    tmp = os.path.join(repo, LEDGER + ".tmp")
    with open(tmp, "w") as fh:
        json.dump(ledger, fh, indent=2, sort_keys=True)
    os.replace(tmp, os.path.join(repo, LEDGER))


# ---------------------------------------------------------------- run

def argv_of(cmd: str) -> list:
    args = shlex.split(cmd)
    exe = shutil.which(args[0])  # npx.cmd on Windows
    return [exe or args[0]] + args[1:]


def execute(repo: str, cmd: str, env: dict, timeout: float | None) -> tuple:
    print(f"gate: $ {cmd}" + (f"  ({' '.join(f'{k}={v}' for k, v in env.items())})" if env else ""), flush=True)
    t0 = time.time()
    try:
        ok = subprocess.run(argv_of(cmd), cwd=repo, env={**os.environ, **env}, timeout=timeout).returncode == 0
        result = "pass" if ok else "fail"
    except subprocess.TimeoutExpired:
        result = "timeout"
    return result, round(time.time() - t0, 1)


def run(repo: str, cfg: dict, plan: dict, fresh: bool) -> dict:
    ledger = {} if fresh else read_ledger(repo)
    files = repo_files(repo)
    smoke = cfg["smoke"]
    every = cfg["gate"]["source"] + cfg["gate"]["shared"] + cfg["gate"]["force"]
    steps = []
    tier = {TIER: plan["seed"][TIER]}
    if plan["typecheck"]:
        steps.append((TYPECHECK, plan["typecheck"], every, {}, None))
    if plan["unit"]:
        steps.append((UNIT, plan["unit"], every, tier, None))
    for p in plan["parts"]:
        env = {**plan["seed"], smoke["parts_env"]: p}
        steps.append((p, smoke["command"], part_globs(cfg, p), env, smoke["timeout_minutes"] * 60))
    report = {"kind": plan["kind"], "steps": []}
    results, built = [], False
    # an unlisted file is in no glob, so each step gets its hash here; else the ledger would call the step green
    loose = plan["unlisted"]
    extra = "\0" + fingerprint(repo, files, loose, "\0".join(loose)) if loose else ""
    for name, cmd, globs, env, timeout in steps:
        fp = fingerprint(repo, files, globs, cmd + "\0" + json.dumps(env, sort_keys=True) + extra)
        old = ledger.get(name)
        if old and old.get("fingerprint") == fp and old.get("result") == "pass":
            report["steps"].append({"name": name, "result": "skipped (green in ledger)", "seconds": 0})
            continue
        if name in plan["parts"] and plan["build"] and not built:
            built = True
            res, secs = execute(repo, plan["build"], {}, None)
            report["steps"].append({"name": "build", "result": res, "seconds": secs})
            if res != "pass":
                results.append(res)
                break
        result, secs = execute(repo, cmd, env, timeout)
        ledger[name] = {"fingerprint": fp, "result": result, "seconds": secs, "when": time.strftime("%Y-%m-%dT%H:%M:%S")}
        write_ledger(repo, ledger)
        report["steps"].append({"name": name, "result": result, "seconds": secs})
        results.append(result)
    report["passed"] = all(r == "pass" for r in results)
    report["seconds"] = round(sum(s["seconds"] for s in report["steps"]), 1)
    report["quarantined"] = plan["quarantined"]
    return report


# ---------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gate.py", description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=["plan", "run"])
    ap.add_argument("--base", help="git ref to diff against (the commit before the row)")
    ap.add_argument("--full", action="store_true", help="every part, full unit suite, full seed tier")
    ap.add_argument("--part", help="with --full: only this part")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--config")
    ap.add_argument("--fresh", action="store_true", help="ignore the ledger")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)
    cfg = load_config(a.config or os.path.join(repo, ".agent", "gate.toml"))
    if not a.full and not a.base:
        ap.error("give --base <ref>, or --full")
    if a.part and not a.full:
        ap.error("--part needs --full")
    changed = [] if a.full else changed_files(repo, a.base)
    plan = make_plan(cfg, changed, full=a.full, only_part=a.part)
    if plan["unlisted"]:
        print(f"gate: note: not in any list of gate.toml: {', '.join(plan['unlisted'])}. "
              "List each one (gate.docs: it needs no test).", file=sys.stderr, flush=True)
    if a.command == "plan":
        print(json.dumps(plan, indent=2))
        return 0
    if plan.get("shared_only"):
        print(f"gate: note: only in gate.shared, so NOTHING ran: {', '.join(plan['shared_only'])}. "
              "Add it to gate.source, smoke.map or smoke.default_for.", file=sys.stderr)
    if plan["kind"] == "nothing":
        print(json.dumps({"kind": "nothing", "passed": True, "seconds": 0, "steps": []}, indent=2))
        return 0
    report = run(repo, cfg, plan, a.fresh)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
