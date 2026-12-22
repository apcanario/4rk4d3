#!/usr/bin/env python3
"""The guard of one repo. Copied from apcanario/toolkit guard/: change it there, not here. Standard library, Python 3.11+.

    guard.py verify [--base <ref>] [--ci]   docs, files, board, secrets, workflows, row gate; exit 1 on a failure
    guard.py docs-check [--base <ref>]      only the docs check
    guard.py kind [--base <ref>]            code=true|false and workflows=true|false, for the workflow
    guard.py time --seconds <n>             CI: warn over 10 minutes of job gate, fail over 20
    guard.py here | stop | precompact       the session hooks
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import tomllib

LOCK = ".agent/guard.lock"
LIMIT = 60          # seconds for one local verify; CI has the job's own time limit
TRIES = 3           # Stop: verify runs before it lets go
SLOW, TOO_SLOW = 600, 1200    # seconds of the job `gate`: a warning, a failure
NOT_SOURCE = ("docs/", "backlog/", "portfolio/", ".agent/", ".agents/", ".claude/", ".github/", "scripts/guard/",
              ".copier-answers.yml")     # the last one is a file: written by `copier update`, read by no build
NEW_LABEL = r'label "ubuntu-26\.04" is unknown'   # the pinned actionlint is older than the image
PIN = re.compile(r"@[0-9a-f]{40}( +#.*)?")


# ---------- helpers ----------

def git(*args, check=True):
    got = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and got.returncode:
        raise SystemExit(f"guard: git {' '.join(args)}: {got.stderr.strip()}")
    return got.stdout.strip("\n") if got.returncode == 0 else ""


def read(path):
    try:
        return pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def profile():
    text = read(".agent/profile.toml")
    return tomllib.loads(text) if text else {}


def base_ref(given=None):
    """CI gives the base. Locally: where this branch left origin/main."""
    if given:
        return git("rev-parse", "--verify", given + "^{commit}")
    for ref in ("origin/main", "main"):
        found = git("merge-base", ref, "HEAD", check=False)
        if found:
            return found
    return git("rev-parse", "HEAD")


def changed(base):
    got = git("-c", "core.quotepath=off", "diff", "--name-only", "--no-renames", base).splitlines()
    got += git("-c", "core.quotepath=off", "ls-files", "--others", "--exclude-standard").splitlines()
    return sorted({f for f in got if f})


def state_dir():
    folder = pathlib.Path(git("rev-parse", "--absolute-git-dir")) / "guard"
    folder.mkdir(exist_ok=True)
    return folder


def digest(data: bytes) -> str:
    """Hash of a guard file. Line ends and the commit of a pinned action do not count: Dependabot moves pins."""
    text = data.decode("utf-8").replace("\r\n", "\n")
    return hashlib.sha256(PIN.sub("@PIN", text).encode()).hexdigest()


# ---------- the checks: each returns a list of failures ----------

def source(files, prof):
    roots = prof.get("paths", {}).get("source")       # optional: folders or files, as ["src/", "index.html"]
    if roots:
        return [f for f in files if any(f == r or f.startswith(r.rstrip("/") + "/") for r in roots)]
    return [f for f in files if not f.startswith(NOT_SOURCE) and not f.endswith(".md")]


def docs_check(files, prof):
    paths = prof.get("paths", {})
    records = [paths.get("changelog") or "docs/CHANGELOG.md"]
    if not os.path.isdir("backlog"):                  # with a board, the next action comes from the board
        records.append(paths.get("next") or "docs/NEXT.md")
    src = [f for f in source(files, prof) if f not in records]
    missing = [r for r in records if r not in files]
    if src and missing:
        return [f"source changed ({', '.join(src[:3])}{', ...' if len(src) > 3 else ''}) "
                f"but {' and '.join(missing)} did not"]
    return []


def files_check():
    text = read(LOCK)
    if not text:
        return [f"{LOCK} is missing"]
    bad = []
    for name, want in json.loads(text)["files"].items():
        path = pathlib.Path(name)
        if not path.is_file():
            bad.append(f"{name} is missing")
        elif digest(path.read_bytes()) != want:
            bad.append(f"{name} is not the toolkit's version")
    for path in sorted(pathlib.Path(".github/workflows").glob("*.y*ml")):
        if path.name not in ("gate.yml", "guard.yml"):
            bad += [f"{path.as_posix()}: a job is also called '{n}'; give it another `name:`"
                    for n in job_names(read(path)) if n in ("gate", "guard")]
    return bad


def job_names(text):
    """The names that GitHub reports: `name:` of the job, else its key."""
    jobs = re.split(r"(?m)^jobs:.*$", text, maxsplit=1)
    if len(jobs) < 2:
        return []
    names = []
    for m in re.finditer(r"(?m)^  ([\w-]+):[^\n]*\n((?:    .*\n?|\s*\n|\s*#.*\n)*)", jobs[1]):
        own = re.search(r"(?m)^    name:\s*['\"]?(.+?)['\"]?\s*(?:#.*)?$", m.group(2))
        names.append(own.group(1) if own else m.group(1))
    return names


def command(argv, timeout=None, token=False):
    """Run it. Return (output, process); process None: it took longer than timeout and was killed."""
    env = {**os.environ, "PYTHONUTF8": "1"}
    if not token:                                     # the tests of a pull request do not get the token of CI
        env = {k: v for k, v in env.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN")}
    group = {"start_new_session": True} if os.name == "posix" else {}
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            errors="replace", env=env, **group)
    try:
        return proc.communicate(timeout=timeout)[0], proc
    except subprocess.TimeoutExpired:
        if os.name == "posix":
            os.killpg(proc.pid, 9)
        else:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        return proc.communicate()[0], None


def verify(base, ci):
    """Run each check that this change needs. Return (failures, notes, seconds per step)."""
    start, files, prof = time.time(), changed(base), profile()
    flows = [f for f in files if re.match(r"\.github/workflows/[^/]+\.ya?ml$", f) and os.path.isfile(f)]
    fails, notes, seconds = [], [], {}

    def step(name, work):
        t0 = time.time()
        fails.extend(f"{name}: {f}" for f in work())
        seconds[name] = round(time.time() - t0, 1)

    def tool(name, *args):
        if not shutil.which(name):
            if ci:
                return [f"{name} is not installed"]
            notes.append(f"{name} is not installed here; CI runs it")
            return []
        out, proc = command([shutil.which(name), *args], token=name == "zizmor")
        return [] if proc.returncode == 0 else [f"exit {proc.returncode}\n{out.strip()}"]

    def secrets():
        flags = ["--no-banner", "--no-color", "--verbose", "--redact", "--ignore-gitleaks-allow"]
        return tool("gitleaks", "git", *flags, f"--log-opts={base}..HEAD", ".")

    def row_gate():
        left = None if ci else max(5, LIMIT - (time.time() - start))
        out, proc = command([sys.executable, ".agent/gate.py", "run", "--base", base], left)
        if proc is None:
            notes.append(f"the row gate did not end in {LIMIT} seconds; CI runs it in full")
            return []
        if ci:
            print(out, flush=True)
        notes.extend(l.removeprefix("gate: note: ") for l in out.splitlines() if l.startswith("gate: note: "))
        if proc.returncode == 0:
            return []
        ran, mark, report = out.rpartition("\n{\n")        # the output of the tests, then gate.py's report
        lines = (ran if mark else out).strip().splitlines()[-25:]
        bad = re.findall(r'"name": "([^"]+)",\s*"result": "(?:fail|timeout)"', report)
        return [f"failed: {', '.join(bad) or 'see below'}\n" + "\n".join(lines)]

    def plain():
        left = None if ci else max(5, LIMIT - (time.time() - start))
        out, proc = command(["sh", "-c", check], left)
        if proc is None:
            notes.append(f"the check did not end in {LIMIT} seconds; CI runs it in full")
            return []
        if ci:
            print(out, flush=True)
        return [] if proc.returncode == 0 else [f"exit {proc.returncode}\n" + "\n".join(out.strip().splitlines()[-25:])]

    check = prof.get("commands", {}).get("check")
    step("docs", lambda: docs_check(files, prof))
    step("files", files_check)
    if os.path.isdir("backlog"):
        def board():
            out, proc = command([sys.executable, ".agent/board.py", "check"])
            return [] if proc.returncode == 0 else [out.strip()]
        step("board", board)
    step("secrets", secrets)
    if flows:
        step("actionlint", lambda: tool("actionlint", "-shellcheck=", "-pyflakes=", "-ignore", NEW_LABEL, *flows))
        step("zizmor", lambda: tool("zizmor", "--no-progress", "--min-severity=medium",
                                    *([] if ci else ["--offline"]), *flows))
    if os.path.isfile(".agent/gate.toml"):
        step("gate", row_gate)
    elif check and source(files, prof):
        step("check", plain)
    elif not check:
        notes.append("no .agent/gate.toml and no commands.check in .agent/profile.toml: NO TEST RUNS")
    seconds["total"] = round(time.time() - start, 1)
    return fails, notes, seconds


def kind(base):
    files = changed(base)
    code = False
    if os.path.isfile(".agent/gate.toml"):
        out, proc = command([sys.executable, ".agent/gate.py", "plan", "--base", base])
        code = proc.returncode != 0 or '"kind": "nothing"' not in out
    elif profile().get("commands", {}).get("check"):
        code = bool(source(files, profile()))
    return {"code": code, "workflows": any(f.startswith(".github/workflows/") for f in files)}


# ---------- the time of the job `gate` ----------

def timings(seconds):
    """Keep what each step of a CI verify took, with the parts of the row gate, for `time`."""
    steps = {k: v for k, v in seconds.items() if k != "total"}
    try:
        parts = {f"gate: {n}": i["seconds"] for n, i in json.loads(read(".gate/ledger.json") or "{}").items()}
    except (ValueError, KeyError, TypeError, AttributeError):
        parts = {}
    if parts:
        steps.pop("gate", None)
    data = {"total": seconds["total"], "steps": {**steps, **parts}}
    (state_dir() / "seconds.json").write_text(json.dumps(data), encoding="utf-8")


def over_time(total):
    """Exit 0 with a warning over SLOW, exit 1 over TOO_SLOW. The next session writes the prune item, not CI."""
    if total <= SLOW:
        return 0
    data = json.loads(read(state_dir() / "seconds.json") or "{}")
    steps = dict(data.get("steps", {}))
    steps["install"] = max(0, total - data.get("total", total))          # all that is not verify
    name = max(steps, key=steps.get)
    add = (f'python3 .agent/board.py add "Prune the gate: {name}" --size S --done-when "gate takes under '
           f'{SLOW // 60} minutes"') if has_board() else f"add a backlog row: prune the gate, step {name}"
    level = "error" if total > TOO_SLOW else "warning"
    print(f"::{level} title=gate-time::gate took {total // 60} min (limit {(TOO_SLOW if level == 'error' else SLOW) // 60}). "
          f"Slowest step: {name} ({round(steps[name])} s). Next session: {add}")
    return 1 if level == "error" else 0


# ---------- you are here ----------

def cut(text, width=150):
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 3].rstrip() + "..."


def last_change(text):
    """The newest entry: the first '## ' heading or the first table row, whichever comes first."""
    ruled = False
    for line in text.splitlines():
        if line.startswith("## "):
            return cut(line.lstrip("# "))
        if re.match(r"\|[\s:|-]+\|\s*$", line):
            ruled = True
        elif ruled and line.startswith("|"):
            return cut(line.strip("| "))
    return "none recorded"


def next_line(text):
    hit = re.search(r"(?m)^\W*NEXT:\s*(.+)$", text)
    if hit:
        return cut(hit.group(1), 300)
    body = [l for l in text.splitlines() if l.strip() and not l.startswith(("#", "```", "<!--"))]
    return cut(body[0], 300) if body else "nothing written in the hand-off file"


def doing():
    out = []
    for path in sorted(pathlib.Path("backlog").glob("*.md")):
        text = read(path)
        if re.search(r"(?m)^state:\s*doing\s*$", text.split("\n---", 1)[0]):
            head = re.search(r"(?m)^# (.+)$", text)
            out.append(cut(f"{path.stem}: {head.group(1) if head else ''}", 110))
    return out


def has_board():
    return os.path.isdir("backlog") and os.path.isfile(".agent/board.py")


def next_item():
    """Pedro's `board.py next` in 8 lines at most: the title, what he must decide, his six action lines."""
    out, _ = command([sys.executable, ".agent/board.py", "next"])
    rows, fenced, due = out.strip().splitlines() or ["the board gives nothing"], False, ""
    keep = []
    for line in rows[1:]:
        if line.startswith("```"):
            fenced = not fenced
        elif fenced:
            continue
        elif line.startswith("due "):
            due = f" ({cut(line, 100)})"
        elif re.match(r"needs Pedro: |\d\. [A-Z]", line):
            keep.append("  " + (line + " a block; read it with: board.py next" if line.endswith(":") else cut(line, 400)))
    return [f"NEXT ACTION: {cut(rows[0], 220)}{due}"] + keep


def here():
    prof = profile()
    paths = prof.get("paths", {})
    origin = git("config", "--get", "remote.origin.url", check=False)
    name = prof.get("name") or re.sub(r"(\.git)?/?$", "", origin).rsplit("/", 1)[-1] or pathlib.Path.cwd().name
    phase = prof.get("phase")
    if not phase:
        try:
            phase = tomllib.loads(read("portfolio/case.toml")).get("status")
        except tomllib.TOMLDecodeError:
            phase = None
    dirty = len(git("status", "--porcelain", check=False).splitlines())
    lines = [f"YOU ARE HERE: {name}" + (f" · phase {phase}" if phase else ""),
             f"Branch: {git('branch', '--show-current', check=False) or 'none (detached)'} · "
             + (f"{dirty} file(s) not committed" if dirty else "all committed")]
    if os.path.isdir("backlog"):
        items = doing()
        lines.append("Doing: " + (items[0] + (f" (and {len(items) - 1} more)" if len(items) > 1 else "")
                                  if items else "nothing"))
    lines.append("Last change: " + last_change(read(paths.get("changelog") or "docs/CHANGELOG.md")))
    if has_board():
        lines += next_item()
    else:
        lines.append("NEXT ACTION: " + next_line(read(paths.get("next") or "docs/NEXT.md")))
    return lines[:12]


def event():
    """The JSON that Claude Code gives to a hook; empty when a person runs the command."""
    try:
        return {} if sys.stdin.isatty() else json.load(sys.stdin)
    except ValueError:
        return {}


def start_hook():
    block = "\n".join(here())
    context = block
    if has_board():
        out, _ = command([sys.executable, ".agent/board.py", "next", "--agent"])
        context += "\n\nThe next item that you, the agent, can take:\n" + out.strip()[:1500]
    note = read(state_dir() / "handoff.md")
    if note and event().get("source") in ("compact", "resume"):
        context += "\n\n" + note[:1500]
    where = profile().get("paths", {}).get("next") or "docs/NEXT.md"
    text = read(where)
    if text:
        room = 9500 - len(context)
        context += f"\n\n--- {where} ---\n" + (text if len(text) <= room else text[:room] + f"\n[cut: read {where}]")
    print(json.dumps({"systemMessage": block,
                      "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}))
    return 0


# ---------- the end of a turn ----------

def tree_state(base):
    """One hash for everything that verify reads."""
    h = hashlib.sha256((base + git("rev-parse", "HEAD") + git("diff", "HEAD", "--binary")).encode())
    for f in git("ls-files", "--others", "--exclude-standard").splitlines():
        if os.path.isfile(f):
            h.update(f.encode() + pathlib.Path(f).read_bytes())
    return h.hexdigest()


def stop_hook():
    got = event()
    base = base_ref()
    if not changed(base):
        return 0
    memory = state_dir() / ("stop-" + re.sub(r"[^\w-]", "", str(got.get("session_id", "none"))) + ".json")
    old = json.loads(read(memory) or "{}")
    now = tree_state(base)
    tries = old.get("tries", 0) if got.get("stop_hook_active", "stop_hook_active" not in got) else 0
    if not tries and old.get("settled") == now:      # nothing changed since it passed or let go
        return 0
    fails, notes, seconds = verify(base, ci=False)
    tries += 1
    if not fails:
        memory.write_text(json.dumps({"settled": tree_state(base)}), encoding="utf-8")
        return 0
    text = "\n".join(fails)
    if tries >= TRIES:
        memory.write_text(json.dumps({"settled": tree_state(base)}), encoding="utf-8")
        print(json.dumps({"systemMessage": f"guard: verify.sh FAILED {TRIES} times. I let go: this work is NOT "
                          f"verified, and the check `gate` will block the merge.\n{text[:1500]}"}))
        return 0
    memory.write_text(json.dumps({"tries": tries}), encoding="utf-8")
    print(json.dumps({"decision": "block", "reason": f"guard: verify.sh failed (try {tries} of {TRIES}). Fix it, "
                      f"do not weaken the check.\n{text[:3000]}"}))
    return 0


def precompact_hook():
    """Facts that a summary loses. Not a tracked file: a script must not write the hand-off over the agent's own."""
    base = base_ref()
    lines = here()[:3] + [f"Commits on this branch: {git('rev-list', '--count', base + '..HEAD')}"]
    lines += ["  " + l for l in git("log", "--format=%h %s", "-5", base + "..HEAD").splitlines()]
    dirty = git("status", "--porcelain").splitlines()
    lines += [f"Not committed: {len(dirty)}"] + ["  " + l for l in dirty[:15]]
    text = f"--- state before the last compaction ({time.strftime('%Y-%m-%d %H:%M')}) ---\n" + "\n".join(lines) + "\n"
    (state_dir() / "handoff.md").write_text(text, encoding="utf-8")
    print("Keep in the summary: the item in work, what is proved and with which command, what is not proved, "
          "and the one next action.\n" + text)
    return 0


# ---------- command line ----------

def main(argv=None):
    p = argparse.ArgumentParser(prog="guard.py")
    p.add_argument("cmd", choices=["verify", "docs-check", "kind", "time", "here", "stop", "precompact"])
    p.add_argument("--seconds", type=int, default=0)
    p.add_argument("--base")
    p.add_argument("--ci", action="store_true")
    a = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    os.chdir(git("rev-parse", "--show-toplevel"))
    if a.cmd in ("here", "stop", "precompact"):
        return {"here": start_hook, "stop": stop_hook, "precompact": precompact_hook}[a.cmd]()
    if a.cmd == "time":
        return over_time(a.seconds)
    base = base_ref(a.base)
    if a.cmd == "kind":
        print("\n".join(f"{k}={'true' if v else 'false'}" for k, v in kind(base).items()))
        return 0
    if a.cmd == "docs-check":
        fails = docs_check(changed(base), profile())
        print("\n".join("FAIL docs: " + f for f in fails) or "docs: OK")
        return 1 if fails else 0
    fails, notes, seconds = verify(base, a.ci)
    if a.ci:
        timings(seconds)
    for line in ["FAIL " + f for f in fails] + ["note: " + n for n in notes]:
        print(line)
    print("verify: " + ("FAIL" if fails else "OK") + " · seconds " + json.dumps(seconds))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
