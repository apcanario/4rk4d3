#!/usr/bin/env python3
"""Lean test gate: from the files changed since a base ref, run only what those files can break.

    gate.py plan --base <ref>          print the plan as JSON (nothing is run)
    gate.py run --base <ref>           run the plan; write .gate/ledger.json; exit 1 if anything failed
    gate.py run --full                 every part, the full unit suite, the full seed tier (the nightly run)

The tier: every step of the row gate runs with GATE_TIER=small, of the full run with GATE_TIER=full. A test or smoke
check that loops over seeds or cases uses its small count when GATE_TIER is "small", else its full count; a check
that asserts a share (a percentage over many seeds) runs only at full. A repo with no such loop ignores it.
    gate.py run --full --part <name>   one part of the full run (a CI matrix cell)
    gate.py split --base <ref> [--public]   how the check `gate` shares the plan out over machines, as JSON
    gate.py run --base <ref> --only <step>... --report <file>   the steps of one of those machines

Options: --repo <dir> (default: the current folder), --config <file> (default: <repo>/.agent/gate.toml),
--fresh (ignore the ledger).

Config: .agent/gate.toml, see gate/README.md and gate/adopt/. Standard library only (Python 3.11+).
"""
import argparse
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import tomllib

LEDGER = os.path.join(".gate", "ledger.json")
PROFILE = os.path.join(".agent", "profile.toml")
UNIT = "unit"
TYPECHECK = "typecheck"
TIER = "GATE_TIER"
# The split of the check `gate` over machines (guard/files/.github/workflows/gate.yml).
MACHINES = 12          # at most, for one pull request. GitHub gives the account 20 at a time, for all repos
CELLS = MACHINES - 2   # one plans, one gives the verdict; gate.yml has an output for each of the rest
# THE RULE, pays(): split when it takes more than SAVES measured seconds off the tests, or when one machine cannot meet the
# limit of 5 minutes (more than FITS of tests: 300 less 70 for the set-up and the verdict) and the split takes more than HELPS off
SAVES, FITS, HELPS = 300, 230, 100
UNKNOWN = 60           # to share a step out that [split.seconds] does not name. It is no reason for a split: nobody measured it
STEP = re.compile(r"[\w.:/-]+")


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

COMMANDS = (("unit", "typecheck"), ("unit", "related"), ("unit", "full"), ("unit", "list"), ("smoke", "build"), ("smoke", "command"))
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


def is_unittest(words: list) -> bool:
    return any(words[i:i + 2] == ["-m", "unittest"] for i in range(len(words)))


def split_config(cfg: dict) -> None:
    """[split] on, [split.seconds], and unit.shards with the two things that it needs."""
    split, unit = cfg.setdefault("split", {}), cfg["unit"]
    secs = split.setdefault("seconds", {})
    if not isinstance(split.get("on", True), bool):
        raise SystemExit("gate.toml: split.on must be true or false")
    if not isinstance(secs, dict) or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in secs.values()):
        raise SystemExit("gate.toml: split.seconds must be a table of step = seconds")
    known = {TYPECHECK, UNIT, *cfg["smoke"]["parts"]}
    if set(secs) - known:
        raise SystemExit(f"gate.toml: split.seconds names steps that are not there: {sorted(set(secs) - known)}")
    shards = unit.setdefault("shards", 1)
    if isinstance(shards, bool) or not isinstance(shards, int) or not 1 <= shards <= CELLS:
        raise SystemExit(f"gate.toml: unit.shards must be a number from 1 to {CELLS}")
    if shards > 1:
        if not unit.get("full") or not unit.get("list") or not all(w in str(unit.get("shard")) for w in ("{n}", "{of}")):
            raise SystemExit('gate.toml: unit.shards needs unit.full, unit.shard with {n} and {of} (`--shard={n}/{of}`), and unit.list, '
                             "the command that prints each test file on its own line (`npx vitest list --filesOnly`). "
                             "Without the list nobody can prove that each file runs in one shard")
        words = shlex.split(unit["full"])
        if is_unittest(words) or words[0] in ("sh", "bash") or words[:1] == ["npm"]:
            raise SystemExit("gate.toml: unit.shard is added at the end of unit.full, so unit.full must be the test runner itself "
                             f"(`npx vitest run`), not: {unit['full']}")
        same = [[w for w in shlex.split(unit.get(k) or unit["full"]) if w not in ("related", "run", "--run")] for k in ("related", "full")]
        if same[0] != same[1]:
            raise SystemExit("gate.toml: with unit.shards the shards of unit.full run in place of unit.related, so both must be the same "
                             f"runner (`npx vitest related --run`, `npx vitest run`), not: {unit['related']} | {unit['full']}")


def can_exclude(cfg: dict) -> None:
    """unit.slow and quarantine.tests reach the runner as `--exclude <file>` (vitest). unittest: see without()."""
    if not cfg["unit"]["slow"] + cfg["quarantine"]["tests"]:
        return
    for key in ("related", "full"):
        words = shlex.split(cfg["unit"].get(key) or "")
        name = "pytest" if any(re.fullmatch(r"(.*/)?(pytest|py\.test)", w) for w in words) else \
            "node --test" if "--test" in words and re.search(r"(^|/)node(\.exe)?$", words[0]) else ""
        if name:
            raise SystemExit(f"gate.toml: unit.slow and quarantine.tests cannot be left out of unit.{key}: `{name}` has no "
                             "`--exclude`. They work with vitest and with `python3 -m unittest`. Skip the test in its "
                             "own file when GATE_TIER is small, and empty the two lists.")


def data_folders(repo: str) -> list:
    """`paths.data` of the profile: folders with private data. They are docs, and no name of a file in them is printed."""
    try:
        with open(os.path.join(repo, PROFILE), "rb") as fh:
            got = tomllib.load(fh).get("paths", {}).get("data") or []
    except FileNotFoundError:
        return []
    got = [got] if isinstance(got, str) else got
    out = [str(d).removeprefix("./").strip("/") for d in got]
    if any(d in ("", ".") or "*" in d or "\\" in d for d in out):
        raise SystemExit('profile.toml: paths.data must name folders, as ["chats/", "search/"]')
    return out


def in_data(path: str, folders) -> bool:
    return any(path == d or path.startswith(d + "/") for d in folders)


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
    smoke.setdefault("full_only", [])
    smoke.setdefault("timeout_minutes", 35)
    cfg.setdefault("seed", {}).setdefault("small", {})
    q = cfg.setdefault("quarantine", {})
    q.setdefault("parts", [])
    q.setdefault("tests", [])
    cfg["unit"].setdefault("slow", [])
    unknown = [p for globs_parts in smoke["map"].values() for p in globs_parts if p not in smoke["parts"]]
    unknown += [p for p in smoke["default"] + smoke["full_only"] + q["parts"] if p not in smoke["parts"]]
    if unknown:
        raise SystemExit(f"gate.toml names parts that are not in smoke.parts: {sorted(set(unknown))}")
    if cfg["unit"].get("map") and not cfg["unit"].get("related"):
        raise SystemExit("gate.toml: unit.map has no effect without unit.related: the tests that it names would not run. "
                         "Set unit.related to the command that takes test files (`npx vitest related --run`, "
                         "`python3 -m unittest`), or name a part for these files in smoke.map")
    if smoke["parts"] and set(smoke["parts"]) <= set(smoke["full_only"]) and not cfg["unit"].get("full"):
        raise SystemExit("gate.toml: smoke.full_only names every part and there is no unit.full, so the row gate would run "
                         "nothing. Set unit.full, or take a part out of smoke.full_only")
    can_exclude(cfg)
    split_config(cfg)
    return cfg


# ---------------------------------------------------------------- git

def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, encoding="utf-8",
                          errors="surrogateescape").stdout


def changed_files(repo: str, base: str) -> list:
    """Files that differ between <base> and the working tree, staged or not, plus untracked files."""
    got = git(repo, "diff", "--name-only", "-z", "--no-renames", base).split("\0")     # -z: no name comes in quotes
    got += git(repo, "ls-files", "-z", "--others", "--exclude-standard").split("\0")
    return sorted({f for f in got if f})


def repo_files(repo: str) -> list:
    return sorted({f for f in git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0") if f})


# ---------------------------------------------------------------- plan

def without(cmd: str, tests: list) -> str:
    """The unit command with some test files left out. unittest has no `--exclude`: this file then runs it."""
    if not tests:
        return cmd
    flags = "".join(" --exclude " + shlex.quote(t) for t in tests)
    words = shlex.split(cmd)
    if not is_unittest(words):
        return cmd + flags
    at = next(i for i in range(len(words)) if words[i:i + 2] == ["-m", "unittest"])
    return shlex.join([*words[:at], os.path.abspath(__file__), "unittest"]) + flags + " -- " + shlex.join(words[at + 2:])


def run_unittest(argv: list) -> int:
    """`gate.py unittest --exclude <file or glob>... -- <the arguments of python -m unittest>`"""
    import unittest
    at = argv.index("--")
    globs, here = argv[2:at:2], os.path.realpath(os.getcwd())

    def out(path):
        name = os.path.relpath(os.path.realpath(path), here).replace(os.sep, "/")
        if matches(name, globs):
            print(f"gate: left out: {name}", file=sys.stderr, flush=True)
            return True
        return False

    class Loader(unittest.TestLoader):
        def _match_path(self, path, full_path, pattern):       # discovery: an excluded file is not even imported
            return super()._match_path(path, full_path, pattern) and not out(full_path)

        def loadTestsFromModule(self, module, *args, **kw):    # a file or a module that is named
            if getattr(module, "__file__", None) and out(module.__file__):
                return self.suiteClass()
            return super().loadTestsFromModule(module, *args, **kw)

    sys.path[0] = os.getcwd()                                  # as `python -m` has it
    unittest.main(module=None, argv=["python -m unittest", *argv[at + 1:]], testLoader=Loader())
    return 0


def make_plan(cfg: dict, changed: list, full: bool = False, only_part: str | None = None, data: tuple | list = ()) -> dict:
    g, smoke, unit, q = cfg["gate"], cfg["smoke"], cfg["unit"], cfg["quarantine"]
    hidden = {f for f in changed if in_data(f, data)}          # counted, never named

    def say(files):
        return ", ".join(dict.fromkeys("a file in a data folder" if f in hidden else f for f in files))
    shown = [f for f in changed if f not in hidden] + ([f"({len(hidden)} in the data folders)"] if hidden else [])
    plan = {"changed": shown, "kind": None, "typecheck": None, "unit": None, "parts": [],
            "quarantined": [], "seed": {}, "build": None, "reasons": {}, "unlisted": [], "full_only": [], "mapped": []}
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
        code = [f for f in changed if not (f in hidden or matches(f, g["docs"])) or matches(f, mapped)]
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
                reasons[p] = ["force: " + say(forced)]
            plan["unit"] = unit.get("full")
        else:
            plan["kind"] = "related"
            for f in code:
                globs = [glob for glob in smoke["map"] if matches(f, [glob])]
                hit = [p for glob in globs for p in smoke["map"][glob]]
                if not globs and matches(f, smoke["default_for"]):
                    hit = list(smoke["default"])
                for p in hit:
                    if say([f]) not in reasons.setdefault(p, []):
                        reasons[p].append(say([f]))
            # vitest related follows static imports only; a test that reads a file by path is named in unit.map
            src = [f for f in code if matches(f, g["source"]) and f not in hidden]
            plan["mapped"] = sorted({t for f in code for glob, ts in by_path.items() if matches(f, [glob]) for t in ts})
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
    later = [] if full else smoke["full_only"]
    plan["full_only"] = [p for p in parts if p in later]
    parts = [p for p in parts if p not in later]
    plan["quarantined"] = [p for p in parts if p in held]
    plan["parts"] = [p for p in parts if p not in held]
    # slow tests not yet on GATE_TIER, and quarantined tests: left out of the row gate, run in the full run
    if plan["unit"] and not full:
        plan["unit"] = without(plan["unit"], unit["slow"] + q["tests"])
    if plan["parts"]:
        plan["build"] = smoke.get("build")
    if not (plan["parts"] or plan["unit"] or plan["typecheck"]):
        plan["kind"] = "nothing"
        if not full:       # listed only in gate.shared: it changes each fingerprint but starts no step
            only = [f for f in code if matches(f, g["shared"])]
            plan["shared_only"] = [say(only)] if only else []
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
    except FileNotFoundError:                                  # words that guard.py knows
        print(f"gate: command not found: {shlex.split(cmd)[0]}", flush=True)
        result = "fail"
    return result, round(time.time() - t0, 1)


def steps_of(cfg: dict, plan: dict, shards: int = 1) -> list:
    """(name, command, globs of its files, environment, time limit) of each step of a plan, in the order of one machine.

    With shards the unit step is the whole suite, not only the related tests: it holds them, and only of the whole suite
    can the gate prove that each file ran in one shard."""
    smoke, unit = cfg["smoke"], cfg["unit"]
    every = cfg["gate"]["source"] + cfg["gate"]["shared"] + cfg["gate"]["force"]
    tier = {TIER: plan["seed"].get(TIER)}
    steps = []
    if plan["typecheck"]:
        steps.append((TYPECHECK, plan["typecheck"], every, {}, None))
    if plan["unit"] and shards > 1:
        whole = without(unit["full"], unit["slow"] + cfg["quarantine"]["tests"])
        steps += [(f"{UNIT}-{n}-of-{shards}", f"{whole} {shard_flag(cfg, n, shards)}", every, tier, None)
                  for n in range(1, shards + 1)]
    elif plan["unit"]:
        steps.append((UNIT, plan["unit"], every, tier, None))
    for p in plan["parts"]:
        env = {**plan["seed"], smoke["parts_env"]: p}
        steps.append((p, smoke["command"], part_globs(cfg, p), env, smoke["timeout_minutes"] * 60))
    return steps


def shard_flag(cfg: dict, n: int, of: int) -> str:
    return cfg["unit"]["shard"].replace("{n}", str(n)).replace("{of}", str(of))


def test_files(repo: str, cfg: dict, flag: str = "") -> list:
    """What unit.list prints, for one shard or for the whole suite. A line that is no file is an error, not noise."""
    cmd = without(cfg["unit"]["list"], cfg["unit"]["slow"] + cfg["quarantine"]["tests"]) + (" " + flag if flag else "")
    got = subprocess.run(argv_of(cmd), cwd=repo, stdout=subprocess.PIPE, encoding="utf-8", errors="replace")
    files = [line.strip() for line in got.stdout.splitlines() if line.strip()]
    if got.returncode or not files or any(not os.path.isfile(os.path.join(repo, f)) for f in files):
        raise ValueError(f"`{cmd}` did not print one test file on each line (exit {got.returncode})")
    return files


def digest(names) -> str:
    return hashlib.sha256("\0".join(names).encode()).hexdigest()[:16]


def share_out(steps: list, cells: int) -> list:
    """[(name, seconds)] over at most so many machines: the longest first, each to the machine with the least to do.

    The fewest machines that end as early as all of them would: a short step waits for nobody on a machine that it shares."""
    def over(count):
        out = [[] for _ in range(count)]
        for name, secs in sorted(steps, key=lambda s: -s[1]):       # stable: equal times keep the order of the plan
            min(out, key=lambda c: sum(s for _, s in c)).append((name, secs))
        return [c for c in out if c]

    def longest(shared):
        return max(sum(s for _, s in c) for c in shared)
    if not steps:
        return []
    best = longest(over(cells))
    return next(got for got in map(over, range(1, cells + 1)) if longest(got) <= best)


def pays(total: float, longest: float) -> bool:
    """guard.py has the same rule, for the note of a repo with one job."""
    return total - longest > SAVES or (total > FITS and total - longest > HELPS)


def split(cfg: dict, plan: dict, public: bool) -> dict:
    """One machine or more? The same input gives the same answer: the job `gate` asks again and compares."""
    if plan["kind"] == "nothing":
        return {"split": False, "why": "no test to run", "plan": {}, "cells": []}
    secs, shards = cfg["split"]["seconds"], cfg["unit"]["shards"] if plan["unit"] else 1
    parts = plan["parts"]
    if len(set(parts)) != len(parts) or not all(STEP.fullmatch(p) for p in parts) \
            or any(re.fullmatch(rf"{TYPECHECK}|{UNIT}(-\d+-of-\d+)?", p) for p in parts):       # one machine takes any name
        return {"split": False, "why": "two steps have one name, or a name has a space or another sign", "plan": {}, "cells": []}
    alone = {name: secs.get(name, UNKNOWN) for name, *_ in steps_of(cfg, plan)}
    steps = [(name, secs.get(UNIT, UNKNOWN) / shards if name.startswith(UNIT + "-") and name not in alone else alone[name])
             for name, *_ in steps_of(cfg, plan, shards)]
    shared = share_out(steps, CELLS)
    # what counts is measured: a step with no number is 0 here, so a repo that says nothing has one machine
    known = [(name, secs.get(UNIT if name not in alone else name, 0) and s) for c in shared for name, s in c]
    longest = max((sum(s for _, s in c) for c in share_out(known, CELLS)), default=0)
    total = sum(secs.get(name, 0) for name in alone)
    on = cfg["split"].get("on", public)
    why = f"{round(total)} s of measured tests, {round(longest)} s when shared out over {len(shared)}; a split must save more than {SAVES} s, or {HELPS} s when there are more than {FITS} s"
    if not on:
        why += "; split is off" + ("" if "on" in cfg["split"] else " (the default of a private repo)")
    return {"split": bool(on and pays(total, longest) and len(shared) > 1), "why": why,
            "plan": {TYPECHECK: bool(plan["typecheck"]), UNIT: bool(plan["unit"]), "parts": plan["parts"]},
            "cells": [{"n": i, "name": ", ".join(n for n, _ in c), "steps": [n for n, _ in c]} for i, c in enumerate(shared, 1)]}


def can_split(cfg: dict) -> bool:
    """Is there a change of this repo that would go over more than one machine? guard/install.py asks: a repo with none gets
    the workflow with one job. The plan with each step saves the most, so it is the only one to look at."""
    plan = {"kind": "force", "typecheck": cfg["unit"].get("typecheck"), "unit": cfg["unit"].get("full"), "build": None, "seed": {}, "unlisted": [],
            "parts": [p for p in cfg["smoke"]["parts"] if p not in cfg["smoke"]["full_only"] + cfg["quarantine"]["parts"]]}
    return split(cfg, plan, True)["split"]


def run(repo: str, cfg: dict, plan: dict, fresh: bool, only: list | None = None) -> dict:
    ledger = {} if fresh else read_ledger(repo)
    files = repo_files(repo)
    steps = steps_of(cfg, plan)
    if only is not None:                                       # one machine of the split: these steps, or an error
        table = {st[0]: st for st in [*steps_of(cfg, plan, cfg["unit"]["shards"]), *steps]}
        if not only or len(set(only)) != len(only) or set(only) - set(table):
            raise SystemExit(f"gate: --only {only}: this change plans {sorted(table)}")
        steps = [table[name] for name in only]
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
            report["steps"].append({"name": "build", "result": res, "seconds": secs, "setup": True})
            if res != "pass":
                results.append(res)
                break
        shard = re.fullmatch(UNIT + r"-(\d+)-of-(\d+)", name) if name not in plan["parts"] else None
        if shard:                                              # which files are in it, for the proof in the job `gate`
            try:
                mine = test_files(repo, cfg, shard_flag(cfg, *map(int, shard.groups())))
                listed = test_files(repo, cfg)
                # a test that unit.map asks for by name and that the runner does not list would run in no shard
                lost = [t for t in plan.get("mapped", []) if t not in {os.path.normpath(f).replace(os.sep, "/") for f in listed}
                        and not matches(t, cfg["unit"]["slow"] + cfg["quarantine"]["tests"])]
                if lost:
                    raise ValueError(f"unit.map asks for {', '.join(lost)}, and unit.list does not print it")
                whole = sorted(digest([f]) for f in listed)
                report.setdefault("shards", []).append({"step": name, "files": [digest([f]) for f in mine], "all": digest(whole)})
            except (ValueError, OSError) as e:
                print(f"gate: {name}: {e}", flush=True)
                report["steps"].append({"name": name, "result": "fail", "seconds": 0})
                results.append("fail")
                continue
        result, secs = execute(repo, cmd, env, timeout)
        ledger[name] = {"fingerprint": fp, "result": result, "seconds": secs, "when": time.strftime("%Y-%m-%dT%H:%M:%S")}
        write_ledger(repo, ledger)
        report["steps"].append({"name": name, "result": result, "seconds": secs})
        results.append(result)
    report["passed"] = all(r == "pass" for r in results) and (only is None or len(results) == len(steps))
    report["seconds"] = round(sum(s["seconds"] for s in report["steps"]), 1)
    report["quarantined"] = plan["quarantined"]
    return report


# ---------------------------------------------------------------- main

def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["unittest"]:                               # written by without(), not a command for a person
        return run_unittest(argv)
    ap = argparse.ArgumentParser(prog="gate.py", description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=["plan", "run", "split"])
    ap.add_argument("--base", help="git ref to diff against (the commit before the row)")
    ap.add_argument("--full", action="store_true", help="every part, full unit suite, full seed tier")
    ap.add_argument("--part", help="with --full: only this part")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--config")
    ap.add_argument("--fresh", action="store_true", help="ignore the ledger")
    ap.add_argument("--public", action="store_true", help="with split: the repo is public, so split.on is true when gate.toml does not say")
    ap.add_argument("--only", action="append", metavar="STEP", help="run only this step of the plan (more than once is fine)")
    ap.add_argument("--report", help="write the report of run to this file too")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)
    cfg = load_config(a.config or os.path.join(repo, ".agent", "gate.toml"))
    if not a.full and not a.base:
        ap.error("give --base <ref>, or --full")
    if a.part and not a.full:
        ap.error("--part needs --full")
    if a.full and (a.only or a.command == "split"):
        ap.error("--only and split are for a change, not for --full")
    changed = [] if a.full else changed_files(repo, a.base)
    plan = make_plan(cfg, changed, full=a.full, only_part=a.part, data=data_folders(repo))
    if plan["unlisted"]:
        print(f"gate: note: not in any list of gate.toml: {', '.join(plan['unlisted'])}. "
              "List each one (gate.docs: it needs no test).", file=sys.stderr, flush=True)
    if plan["full_only"]:
        print(f"gate: note: only the full run has: {', '.join(plan['full_only'])}", file=sys.stderr, flush=True)
    if a.command == "plan":
        print(json.dumps(plan, indent=2))
        return 0
    if a.command == "split":
        print(json.dumps(split(cfg, plan, a.public)))
        return 0
    if plan.get("shared_only"):
        print(f"gate: note: only in gate.shared, so NOTHING ran: {', '.join(plan['shared_only'])}. "
              "Add it to gate.source, smoke.map or smoke.default_for.", file=sys.stderr)
    if plan["kind"] == "nothing" and a.only:
        raise SystemExit(f"gate: --only {a.only}: this change plans no step")
    if plan["kind"] == "nothing":
        print(json.dumps({"kind": "nothing", "passed": True, "seconds": 0, "steps": []}, indent=2))
        return 0
    report = run(repo, cfg, plan, a.fresh, a.only)
    if a.report:
        with open(a.report, "w", encoding="utf-8") as fh:
            json.dump(report, fh)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
