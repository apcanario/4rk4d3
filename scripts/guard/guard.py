#!/usr/bin/env python3
"""The guard of one repo. Copied from apcanario/toolkit guard/: change it there, not here. Standard library, Python 3.11+.

    guard.py verify [--base <ref>] [--ci]   docs, files, board, secrets, workflows, row gate; exit 1 on a failure
    guard.py docs-check [--base <ref>]      only the docs check
    guard.py kind [--base <ref>]            code=true|false and workflows=true|false, for the workflow
    guard.py install                        CI: the npm and pip packages and the browser that the row gate needs
    guard.py split [--base <ref>]           CI: does this change go over more than one machine? For the job `plan`
    guard.py cell [--base <ref>]            CI: the steps of one of these machines
    guard.py time --seconds <n>             CI: say how long the check took: near the limit over 4 minutes, a fault to repair over 5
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
import tempfile
import time
import tomllib

LOCK = ".agent/guard.lock"
LIMIT = 60          # seconds for one local verify; CI has the job's own time limit
TRIES = 3           # Stop: verify runs before it lets go
# Seconds of work of one check: the plan, the longest machine with its set-up, the job `gate`. Not the wait for a free machine.
NEAR, FAULT = 240, 300        # corrected for a slow machine: a warning, a fault to repair. Both stay green
TOO_SLOW = 1200               # not corrected: red
SAVES, FITS, HELPS = 300, 230, 100    # the rule of gate.py pays()
GUIDE = "docs/plans/gate-5/apps.md of apcanario/toolkit"
NOT_SOURCE = ("docs/", "backlog/", "portfolio/", ".agent/", ".agents/", ".claude/", ".github/", "scripts/guard/",
              ".copier-answers.yml", ".gitleaks.toml", ".gitleaksignore")     # files that no build reads
MISSING = "packages missing"
NEW_LABEL = r'label "ubuntu-26\.04" is unknown'   # the pinned actionlint is older than the image
RUNNER_FILES = ("GITHUB_ENV", "GITHUB_PATH", "GITHUB_OUTPUT", "GITHUB_STATE")     # a test must not write for a later step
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


def data_folders(prof):
    """`paths.data`: folders with private data, as ["chats/", "search/"]. No name or line of a file in them is printed."""
    got = prof.get("paths", {}).get("data") or []
    got = [got] if isinstance(got, str) else got
    out = [str(d).removeprefix("./").strip("/") for d in got]
    if any(d in ("", ".") or "*" in d or "\\" in d for d in out):
        raise SystemExit('guard: paths.data of .agent/profile.toml must name folders, as ["chats/", "search/"]')
    return out


def in_data(path, folders):
    return any(path == d or path.startswith(d + "/") for d in folders)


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
    got = git("diff", "--name-only", "-z", "--no-renames", base).split("\0")       # -z: no name comes in quotes
    got += git("ls-files", "-z", "--others", "--exclude-standard").split("\0")
    return sorted({f for f in got if f})


def state_dir():
    folder = pathlib.Path(git("rev-parse", "--absolute-git-dir")) / "guard"
    folder.mkdir(exist_ok=True)
    return folder


def digest(data: bytes) -> str:
    """Hash of a guard file. Line ends and the commit of a pinned action do not count: Dependabot moves pins."""
    text = data.decode("utf-8").replace("\r\n", "\n")
    return hashlib.sha256(PIN.sub("@PIN", text).encode()).hexdigest()


# ---------- the packages that the checks need ----------

def npm_folders(prof):
    """The root when it has a lock file, and the folders of `paths.npm`, as ["kit/"]."""
    more = prof.get("paths", {}).get("npm") or []
    more = [str(f).removeprefix("./").strip("/") for f in ([more] if isinstance(more, str) else more)]
    if any(not f or ".." in f.split("/") for f in more):
        raise SystemExit("guard: paths.npm of .agent/profile.toml must name folders of this repo")
    return ["."] * os.path.isfile("package-lock.json") + [f for f in more if f != "."]


MIRRORS = "/etc/apt/apt-mirrors.txt"                # of GitHub's Ubuntu image: the servers, the nearest first


def fetch_packages(folder, *playwright, browser="chromium"):
    """The Ubuntu packages of the browser, downloaded before `--with-deps` installs them. Never fails the check.

    Ubuntu's server gives now and then one machine 57 kB a second and the others 50 MB (rstr, 23 Dec 2026: 387 s for 22 MB,
    in two runs of two). So a download has a time limit, and the next try goes on from there, from another server. Only the
    download is stopped, never an install."""
    if os.environ.get("GITHUB_ACTIONS") != "true" or not shutil.which("sudo"):
        return
    subprocess.run(["sudo", "timeout", "-k", "5", "60", "apt-get", "-q", "update"], stdout=subprocess.DEVNULL)
    try:
        said = subprocess.run([shutil.which(playwright[0]) or playwright[0], *playwright[1:], "install-deps", "--dry-run", browser],
                              cwd=folder, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return
    # "Missing system dependencies (2):" and one name on each line (1.63), or before that the whole command of apt-get
    new = re.search(r"Missing system dependencies \(\d+\):\n((?:  \S+\n?)+)", said.stdout)
    old = re.search(r"apt-get install ([^\"'&|;\n]+)", said.stdout)
    names = [w for w in (new or old).group(1).split() if re.fullmatch(r"[a-z0-9][a-z0-9.+:-]*", w)] if new or old else []
    if not names:
        if "are installed" not in said.stdout:
            print("::warning::guard: the package list of playwright is not read, so its download has no time limit", flush=True)
        return
    for limit in (30, 45, 90) if browser == "chromium" else (60, 90, 180):          # WebKit is six times larger
        print(f"guard: the browser's {len(names)} packages, at most {limit} s", flush=True)
        if subprocess.run(["sudo", "timeout", "-k", "5", str(limit), "apt-get", "-q", "install", "-y", "--no-install-recommends",
                           "--download-only", *names]).returncode == 0:
            return
        if os.path.isfile(MIRRORS):
            subprocess.run(["sudo", "sed", "-i", "/azure/d", MIRRORS])


def install():
    """On GitHub, before the row gate. Exit 1 at the first command that fails."""
    def run(folder, *argv):
        print(f"guard: {folder}$ {' '.join(argv)}", flush=True)
        if subprocess.run([shutil.which(argv[0]) or argv[0], *argv[1:]], cwd=folder).returncode:
            raise SystemExit(f"guard: failed in {folder}: {' '.join(argv)}")
    browser = ("playwright", "install", "--with-deps", "chromium")
    for folder in npm_folders(profile()):
        if not os.path.isfile(f"{folder}/package-lock.json"):
            raise SystemExit(f"guard: paths.npm names {folder}, which has no package-lock.json")
        run(folder, "npm", "ci")
        if os.path.isdir(f"{folder}/node_modules/playwright"):
            fetch_packages(folder, "npx", "playwright")
            run(folder, "npx", *browser)
    if os.path.isfile("requirements.txt"):
        run(".", "pip", "install", "-r", "requirements.txt")
        if re.search(r"(?mi)^\s*(pytest-)?playwright\b", read("requirements.txt")):
            fetch_packages(".", "python3", "-m", "playwright")
            run(".", "python3", "-m", *browser)
    return 0


def missing_packages(prof):
    """The commands that this machine still needs: a new cloud session has a clone and no packages."""
    out = []
    for folder in npm_folders(prof):
        try:
            needs = any(k for k in json.loads(read(f"{folder}/package-lock.json") or "{}").get("packages", {}))
        except (ValueError, AttributeError):
            needs = False
        if needs and not os.path.isdir(f"{folder}/node_modules"):
            out.append("npm ci" if folder == "." else f"(cd {folder} && npm ci)")
    from importlib import metadata
    for line in read("requirements.txt").splitlines():
        name = re.match(r"\s*([A-Za-z0-9][\w.-]*)", line)
        if name and ";" not in line and "://" not in line:       # a marker or a URL: not judged here
            try:
                metadata.version(name.group(1))
            except metadata.PackageNotFoundError:
                out.append("pip install -r requirements.txt")
                break
    return " && ".join(out)


def lacks_package(out):
    """Does the output of a failed test say that a package or its program is not there? A missing file of the repo does not count."""
    own = {part.removesuffix(".py") for f in git("ls-files", "-z").split("\0") for part in f.split("/")}
    for name in re.findall(r"Cannot find (?:module|package) ['\"]([^'\"]+)['\"]", out):
        if "node_modules" in name or not re.match(r"[./\\#~]|@/|[A-Za-z]:[/\\]|file:", name):      # `@/x`, `~/x`, `#x`: an alias
            return True
    if any(name.split(".")[0] not in own for name in re.findall(r"No module named ['\"]?([\w.]+)", out)):
        return True
    return bool(re.search(r"(?m)command not found|^(?:/bin/)?(?:sh|dash|bash): (?:line )?(?:\d+: )?[\w@./-]+: not found"
                          r"|is not recognized as an internal or external command"
                          r"|npx canceled due to missing packages|npm (?:error|ERR!) could not determine executable to run"
                          r"|error TS2688: Cannot find type definition file for '[^'./]"          # tsc: `types` of tsconfig.json
                          r"|error TS2875: This JSX tag requires the module path '[^'./]"
                          r"|Do you need to install type definitions for ", out))


# ---------- the checks: each returns a list of failures ----------

def source(files, prof):
    data = data_folders(prof)
    ours = "tools/tokens.mjs" if "tools/tokens.mjs" in json.loads(read(LOCK) or "{}").get("files", {}) else None    # the toolkit's
    files = [f for f in files if not in_data(f, data) and f != ours]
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


def taken_check(data):
    """The files that the toolkit's take.py brought: each is still the one of the lock.json beside it."""
    bad, again = [], "put it back from git. A change goes in apcanario/toolkit, then take it again (ui/take.py; a look: template/tasks.py)"
    for lock in sorted(set(git("ls-files", "-z", "-co", "--exclude-standard", "--", "lock.json", "**/lock.json").split("\0")) - {""}):
        text, folder = read(lock), pathlib.Path(lock).parent
        try:
            got = json.loads(text)
        except ValueError:                            # broken, as after a merge: only its text says whose it is
            got = {"repo": "apcanario/toolkit"} if re.search(r'"repo"\s*:\s*"apcanario/toolkit"', text) else {}
        if not isinstance(got, dict) or got.get("repo") != "apcanario/toolkit":        # of another tool
            continue
        files = got.get("files")
        if not files or not isinstance(files, dict):
            bad.append((lock, f"{lock} is broken or names no file: {again}"))
            continue
        for name, want in files.items():
            path = folder / name
            if not path.resolve().is_relative_to(folder.resolve()):                    # it is not read
                bad.append((lock, f"{lock} names {name}, outside its folder: {again}"))
                continue
            body = path.read_bytes() if path.is_file() else None                       # bytes: a look has fonts
            if body is None or want not in [hashlib.sha256(b).hexdigest() for b in (body, body.replace(b"\r\n", b"\n"))]:
                bad.append((path.as_posix(), f"{path.as_posix()} is {'missing' if body is None else 'edited by hand'}, says {lock}: {again}"))
    hidden = sum(in_data(where, data) for where, _ in bad)
    return [said for where, said in bad if not in_data(where, data)] + \
        [f"{hidden} fault(s) in copies from the toolkit in the data folders (paths.data): the names are not shown"] * bool(hidden)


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


def clean_env(token=False):
    """The tests of a pull request do not get the token of CI, nor the files that speak to the runner."""
    drop = RUNNER_FILES + (() if token else ("GH_TOKEN", "GITHUB_TOKEN"))
    return {**{k: v for k, v in os.environ.items() if k not in drop}, "PYTHONUTF8": "1"}


def command(argv, timeout=None, token=False):
    """Run it. Return (output, process); process None: it took longer than timeout and was killed."""
    env = clean_env(token)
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


def verify(base, ci, skipped=None):
    """Run each check that this change needs. Return (failures, notes, seconds per step).

    `skipped`: a list that gets the name of each check that this change needs and that did not run here."""
    start, files, prof = time.time(), changed(base), profile()
    skipped, data = [] if skipped is None else skipped, data_folders(prof)
    flows = [f for f in files if re.match(r"\.github/workflows/[^/]+\.ya?ml$", f) and os.path.isfile(f)]
    fails, notes, seconds = [], [], {}

    def step(name, work):
        t0 = time.time()
        fails.extend(f"{name}: {f}" for f in work())
        seconds[name] = round(time.time() - t0, 1)

    def tool(name, *args, show=lambda out: out.strip()):
        exe = shutil.which(name) or (None if ci else shutil.which(name, path=str(state_dir() / "bin")))
        if not exe:
            if ci:
                return [f"{name} is not installed"]
            notes.append(f"{name} is not installed here; CI runs it. To have it here: sh scripts/guard/tools.sh")
            skipped.append(name)
            return []
        out, proc = command([exe, *args], token=name == "zizmor")
        return [] if proc.returncode == 0 else [f"exit {proc.returncode}\n{show(out)}"]

    def secrets():
        flags = ["--no-banner", "--no-color", "--redact", "--ignore-gitleaks-allow", f"--log-opts={base}..HEAD"]
        if not data:
            return tool("gitleaks", "git", *flags, "--verbose", ".")
        path = state_dir() / "leaks.json"             # its own output names each file: only the report is read

        def show(_):
            try:
                found = json.loads(read(path) or "[]")
            except ValueError:
                found = []
            open_ = [f for f in found if not in_data(f.get("File", ""), data)]
            lines = [f"{f['File']}:{f.get('StartLine')} {f.get('RuleID')} in {f.get('Commit', '')[:7]}" for f in open_]
            if len(open_) < len(found):
                lines.append(f"{len(found) - len(open_)} in the data folders (paths.data): the names are not shown")
            return "\n".join(lines) or "gitleaks stopped; its message is not shown, because this repo has paths.data"
        try:
            return tool("gitleaks", "git", *flags, "--report-format=json", f"--report-path={path}", ".", show=show)
        finally:
            path.unlink(missing_ok=True)

    def tests_failed(why, out):
        """A failure is a failure. Only here, when its output names a package that is missing, it proves nothing: let go."""
        want = missing_packages(prof) if not ci and lacks_package(out) else ""
        if not want:
            return [why]
        notes.append(f"{MISSING}: run `{want}`, then verify.sh again. The tests failed without them, so NOTHING is proved")
        skipped.append(f"the tests ({MISSING}: run `{want}`)")
        return []

    def row_gate():
        if ci and "GATE_PLAN" in os.environ:          # the workflow has a job `plan`: did the work go to other machines?
            bad, here_too = split_verdict(base)
            if bad or not here_too:
                return bad
        left = None if ci else max(5, LIMIT - (time.time() - start))
        # --fresh in CI: a ledger that somebody committed must not call a step green
        out, proc = command([sys.executable, ".agent/gate.py", "run", "--base", base, *(["--fresh"] if ci else [])], left)
        if proc is None:
            notes.append(f"the row gate did not end in {LIMIT} seconds; CI runs it in full")
            skipped.append("the end of the row gate")
            return []
        if ci:
            print(out, flush=True)
        notes.extend(l.removeprefix("gate: note: ") for l in out.splitlines() if l.startswith("gate: note: "))
        if proc.returncode == 0:
            return []
        ran, mark, report = out.rpartition("\n{\n")        # the output of the tests, then gate.py's report
        lines = (ran if mark else out).strip().splitlines()[-25:]
        bad = re.findall(r'"name": "([^"]+)",\s*"result": "(?:fail|timeout)"', report)
        why = f"failed: {', '.join(bad) or 'see below'}\n" + "\n".join(lines)
        return tests_failed(why, ran) if mark else [why]          # no report: gate.py refused its config, no test ran

    def plain():
        left = None if ci else max(5, LIMIT - (time.time() - start))
        out, proc = command(["sh", "-c", check], left)
        if proc is None:
            notes.append(f"the check did not end in {LIMIT} seconds; CI runs it in full")
            skipped.append("the end of the check")
            return []
        if ci:
            print(out, flush=True)
        return [] if proc.returncode == 0 else \
            tests_failed(f"exit {proc.returncode}\n" + "\n".join(out.strip().splitlines()[-25:]), out)

    check = prof.get("commands", {}).get("check")
    step("docs", lambda: docs_check(files, prof))
    step("files", lambda: files_check() + taken_check(data))
    if os.path.isdir("backlog"):
        def board():
            out, proc = command([sys.executable, ".agent/board.py", "check"])
            return [] if proc.returncode == 0 else [out.strip()]
        step("board", board)
    step("secrets", secrets)
    if flows:
        online = ci and os.environ.get("GITHUB_ACTIONS") == "true"     # a token of a session gets a 401 there
        step("actionlint", lambda: tool("actionlint", "-shellcheck=", "-pyflakes=", "-ignore", NEW_LABEL, *flows))
        step("zizmor", lambda: tool("zizmor", "--no-progress", "--min-severity=medium",
                                    *([] if online else ["--offline"]), *flows))
    if os.path.isfile(".agent/gate.toml"):
        step("gate", row_gate)
    elif check and source(files, prof):
        step("check", plain)
    elif not check:
        notes.append("no .agent/gate.toml and no commands.check in .agent/profile.toml: NO TEST RUNS")
        skipped.append("tests (none is configured)")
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


# ---------- the tests on more than one machine (gate.yml: plan, part, gate) ----------

def split_plan(base):
    """What gate.py says for this change. It raises when gate.py fails: no plan is never a small plan."""
    if not os.path.isfile(".agent/gate.toml"):
        return {"split": False, "why": "no .agent/gate.toml", "plan": {}, "cells": []}
    public = ["--public"] if os.environ.get("GATE_PRIVATE") == "false" else []
    got = subprocess.run([sys.executable, ".agent/gate.py", "split", "--base", base, *public], stdout=subprocess.PIPE,
                         text=True, encoding="utf-8", env=clean_env())
    if got.returncode:
        raise SystemExit("guard: gate.py made no plan")
    return json.loads(got.stdout)


def one_line(data):
    return json.dumps(data, separators=(",", ":"))


def split_job(base):
    """The job `plan`: its outputs. The job `gate` makes the same plan again and compares."""
    want = split_plan(base)
    print(f"guard: {want['why']}: {'over ' + str(len(want['cells'])) + ' machines' if want['split'] else 'one machine'}", file=sys.stderr)
    print(f"split={'true' if want['split'] else 'false'}\ncells={one_line(want['cells'] if want['split'] else [])}")
    return 0


YARD = """
import json, random, time
r = random.Random(5)
rows = [{"id": i, "name": "%06x" % r.getrandbits(24), "at": [r.random() for _ in range(4)]} for i in range(6000)]
t = time.perf_counter()
for _ in range(12):
    back = json.loads(json.dumps(rows))
    back.sort(key=lambda x: x["name"])
    seen = {w: len(w) for w in " ".join(x["name"] for x in back).split("a")}
print(time.perf_counter() - t)
"""
NORMAL = 0.59       # seconds of YARD on a normal machine of GitHub (guard/README.md, "Times"). A change of YARD needs a new number
MOST = 2            # a machine is never called slower than this: a broken yardstick must not hide a slow check


def yardstick():
    """Seconds of a fixed piece of work, on each core at the same time, some rounds: how quick is this machine now?

    No test is in it, so only the machine changes it. An empty list: not measured, and then nothing is corrected."""
    out, rounds = [], os.environ.get("GUARD_YARD", "")              # GUARD_YARD=0: the tests of the toolkit
    for _ in range(int(rounds) if rounds.isdigit() else 3):
        procs = []
        try:
            for _ in range(os.cpu_count() or 1):
                procs.append(subprocess.Popen([sys.executable, "-I", "-c", YARD], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True))
            out += [float(p.communicate(timeout=30)[0]) for p in procs]
        except (OSError, ValueError, subprocess.TimeoutExpired):       # it never fails a check
            for p in procs:
                p.kill()
                p.communicate()
            return []
    return out


def slower(before, after):
    """How many times slower than a normal machine, by the quicker of the two times. A quick one is 1: it makes no check slow.

    After the tests a server that they left can still run, and its load is no slow machine: it must not hide a fault."""
    times = min((t for t in (before, after) if t), key=lambda t: sum(t) / len(t), default=[])
    got = round(min(MOST, max(1, sum(times) / len(times) / NORMAL)), 2) if times else 1
    if times:
        name = re.search(r"(?m)^model name\s*:\s*(.+)$", read("/proc/cpuinfo"))
        print(f"guard: yardstick {sum(times) / len(times):.3f} s ({min(times):.3f} to {max(times):.3f}), normal {NORMAL}: this machine "
              f"counts as {got} times slower ({os.cpu_count()} cores, {name.group(1) if name else 'unknown'}, Python {sys.version.split()[0]})", flush=True)
    return got


def slow_of(got):
    """`slow` of a receipt or of seconds.json. What is no number from 1 to MOST corrects nothing."""
    value = got.get("slow")
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and 1 <= value <= MOST else 1


def cell_job(base):
    """One machine of the job `part`: run its steps, and write a receipt as the output c<n>. Exit 1 when a step fails."""
    cell = json.loads(os.environ["CELL"])
    number, steps = int(cell["n"]), cell["steps"]
    speed = yardstick()
    seen = split_plan(base)["plan"]                   # after the packages came: did their scripts change a file that starts a step?
    with tempfile.TemporaryDirectory() as tmp:
        report = os.path.join(tmp, "report.json")
        code = subprocess.run([sys.executable, ".agent/gate.py", "run", "--base", base, "--fresh", "--report", report,
                               *(a for name in steps for a in ("--only", name))], env=clean_env()).returncode
        got = json.loads(read(report) or "{}")
    slow = slower(speed, yardstick())
    began = os.environ.get("START", "")
    said = {"head": git("rev-parse", "HEAD"), "plan": seen, "steps": got.get("steps", []), "shards": got.get("shards"), "slow": slow,
            "seconds": int(time.time()) - int(began) if began.isdigit() else 0}
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
        fh.write(f"c{number}={one_line(said)}\n")
    return 1 if code or not got.get("passed") else 0


def receipts():
    """{number of the machine: what it wrote}. A receipt that cannot be read is no receipt."""
    out = {}
    try:
        said = json.loads(os.environ.get("GATE_SAID") or "{}") or {}
    except ValueError:
        said = {}
    for key, text in said.items():
        try:
            got = json.loads(text)
            if re.fullmatch(r"c\d+", key) and isinstance(got, dict) and isinstance(got.get("steps"), list):
                out[int(key[1:])] = got
        except (ValueError, TypeError):
            pass
    return out


def planned_names(plan, names):
    """Is each step of the plan in `names`, once? The unit step can be there as unit-1-of-3 to unit-3-of-3."""
    want = [n for n in ("typecheck", "unit") if plan.get(n)] + list(plan.get("parts", []))
    shards = [m for m in (re.fullmatch(r"unit-(\d+)-of-(\d+)", n) for n in names if n not in want) if m]
    if shards and "unit" in want:
        of = int(shards[0].group(2))
        want = [n for n in want if n != "unit"] + [f"unit-{i}-of-{of}" for i in range(1, of + 1)]
    return sorted(want) == sorted(names)


def shards_whole(shards, names):
    """Is each test file in exactly one shard? Return the reason when not. `names`: the unit steps that were planned."""
    if not all(isinstance(s, dict) and isinstance(s.get("files"), list) and s["files"] and s.get("all") for s in shards) \
            or [s.get("step") for s in shards] != names:
        return "a shard did not say which test files it has"
    files = sorted(f for s in shards for f in s["files"])
    if len(set(files)) != len(files):
        return "a test file is in more than one shard"
    if {s["all"] for s in shards} != {hashlib.sha256("\0".join(files).encode()).hexdigest()[:16]}:     # as gate.py digest()
        return "a test file is in no shard, or the machines do not have the same list"
    return ""


def split_verdict(base):
    """The heart of the split. Return (failures, True when the tests must run on this machine).

    Green only when GitHub says that the plan and every machine ended well, the plan is the one that this job makes from
    the same commit, each planned step is on one machine, and each machine wrote that each of its steps passed."""
    env = {k: os.environ.get(k, "") for k in ("GATE_PLAN", "GATE_SPLIT", "GATE_CELLS", "GATE_PART")}
    if env["GATE_PLAN"] != "success":
        return [f"the job `plan` ended with '{env['GATE_PLAN']}', so nobody knows what had to run"], False
    try:
        want = split_plan(base)
    except (SystemExit, ValueError) as e:
        return [f"no plan: {e}"], False
    flag, cells = ("true", want["cells"]) if want["split"] else ("false", [])
    if env["GATE_SPLIT"] != flag or env["GATE_CELLS"] != one_line(cells):
        return ["the job `plan` planned something else than this job does for the same commit"], False
    if not want["split"]:
        if env["GATE_PART"] != "skipped":
            return [f"one machine was planned, and the job `part` ended with '{env['GATE_PART']}'"], False
        return [], True
    bad, said, head = [], receipts(), git("rev-parse", "HEAD")
    names = [name for c in cells for name in c["steps"]]
    if not names or not planned_names(want["plan"], names):
        bad.append(f"the machines do not have each planned step once: {', '.join(names) or 'none'}")
    shards, units = [], []
    for c in cells:
        got = said.get(c["n"])
        if not got:
            bad.append(f"machine {c['n']} ({c['name']}) wrote no result: it failed early, was stopped or never started")
            continue
        steps = [(s.get("name"), s.get("result")) for s in got["steps"] if not s.get("setup")]
        broken = [f"{s.get('name')} ({s.get('result')})" for s in got["steps"] if s.get("result") != "pass"]
        if broken:
            bad.append(f"failed: {', '.join(broken)}. The output is in the job `gate part {c['n']}`")
        elif [n for n, _ in steps] != c["steps"]:
            bad.append(f"machine {c['n']} had to run {', '.join(c['steps'])} and ran {', '.join(str(n) for n, _ in steps) or 'nothing'}")
        if got.get("head") != head:
            bad.append(f"machine {c['n']} tested another commit")
        if got.get("plan") != want["plan"]:
            bad.append(f"machine {c['n']} plans other steps after the install: it wrote files that start a step. Put them in "
                       ".gitignore, or set split.on = false in .agent/gate.toml")
        units += [n for n in c["steps"] if re.fullmatch(r"unit-\d+-of-\d+", n) and n not in want["plan"]["parts"]]
        shards += got.get("shards") or []
    if env["GATE_PART"] != "success":
        bad.append(f"GitHub says '{env['GATE_PART']}' for the machines, not 'success'")
    why = shards_whole(shards, units) if units and not bad else ""
    if why:
        bad.append(f"unit tests: {why}")
    return bad, False


# ---------- the time of the check `gate` ----------

def pays(total, longest):
    """The rule of gate.py: are these seconds of tests worth more than one machine?"""
    return total - longest > SAVES or (total > FITS and total - longest > HELPS)


def timings(seconds, slow=1):
    """Keep what each step of a CI verify took, with the parts of the row gate, for `time`. The numbers for
    [split.seconds] are corrected: each step ran on another machine, and they are compared with each other."""
    steps = {k: v for k, v in seconds.items() if k != "total"}
    try:
        parts = {f"gate: {n}": i["seconds"] for n, i in json.loads(read(".gate/ledger.json") or "{}").items()}
    except (ValueError, KeyError, TypeError, AttributeError):
        parts = {}
    work, by = 0, {}
    if os.environ.get("GATE_SPLIT") == "true":        # the steps ran on other machines, at the same time
        said = [(slow_of(got), [i for i in got["steps"] if isinstance(i.get("seconds"), (int, float))]) for got in receipts().values()]
        parts = {f"gate: {i['name']}": i["seconds"] for _, each in said for i in each if not i.get("setup")}
        by = {f"gate: {i['name']}": its for its, each in said for i in each}
        work = max((sum(i["seconds"] for i in each) for _, each in said), default=0)
    if parts:
        steps.pop("gate", None)
        last = {}
        for name, secs in parts.items():
            short = re.sub(r"^unit-\d+-of-\d+$", "unit", name.removeprefix("gate: "))
            last[short] = last.get(short, 0) + secs / by.get(name, slow)
        last = {n: round(s) for n, s in last.items()}
        print("guard: measured, for [split.seconds] of .agent/gate.toml: " + ", ".join(f'"{n}" = {s}' for n, s in last.items()))
        if "GATE_PLAN" not in os.environ and pays(sum(last.values()), max(last.values())):       # the workflow with one job
            print("::notice title=gate-split::These tests are long enough for more than one machine: write the numbers above in "
                  "[split.seconds] of .agent/gate.toml, then run guard/install.py of the toolkit (gate/README.md)")
    data = {"total": seconds["total"] + work, "verify": seconds["total"], "steps": {**steps, **parts}, "slow": slow}
    (state_dir() / "seconds.json").write_text(json.dumps(data), encoding="utf-8")


def kept():
    """What timings() wrote. Nothing, when the verify step never got there."""
    try:
        got = json.loads(read(state_dir() / "seconds.json") or "{}")
    except ValueError:
        got = {}
    return got if isinstance(got, dict) else {}


def corrected(seconds, tests, slow):
    """Only the tests and the build are corrected: the yardstick measures the processor, and a set-up is mostly download."""
    tests = min(max(tests, 0), seconds)
    return seconds - tests + tests / slow


def waited(now):
    """(seconds that a person waits, those without the wait for a free machine, the same corrected for slow machines,
    seconds of all machines, machines).

    A second attempt keeps the plan of the first one, from an hour ago: then the wait is the longest machine and this job."""
    def number(key):
        return int(os.environ[key]) if os.environ.get(key, "").isdigit() else None
    own = now - (number("OWN") or now)
    parts = [(got["seconds"], corrected(got["seconds"], sum(i["seconds"] for i in got["steps"] if isinstance(i.get("seconds"), (int, float))), slow_of(got)))
             for got in receipts().values() if isinstance(got.get("seconds"), int)] \
        if os.environ.get("GATE_SPLIT") == "true" else []
    plan = number("PLAN_TOOK") or 0
    start = number("PLAN_START")
    fresh = start and os.environ.get("PLAN_ATTEMPT") == os.environ.get("GITHUB_RUN_ATTEMPT")
    before = plan if fresh else 0
    work = before + max((secs for secs, _ in parts), default=0) + own
    data = kept()                                     # `verify`: seconds of the checks on this machine. Its set-up is not in it
    fair = round(before + max((fair for _, fair in parts), default=0) + corrected(own, data.get("verify", 0), slow_of(data)))
    total = max(work, now - start) if fresh else work
    return total, work, fair, plan + sum(secs for secs, _ in parts) + own, len(parts) + (2 if "PLAN_TOOK" in os.environ else 1)


def slowest(work):
    """(name, seconds) of the step that took longest. `install` is all that is no check."""
    data = kept()
    steps = {n.removeprefix("gate: "): s for n, s in data.get("steps", {}).items()}
    steps["install"] = max(0, work - data.get("total", work))
    name = max(steps, key=steps.get)
    return name, round(steps[name])


def time_job():
    """The job `gate`, at its end: the line that a person and drift/ read, then the limits."""
    total, work, fair, machine, count = waited(int(time.time()))
    line = (f"seconds={total} code={os.environ.get('CODE') or 'unknown'} machine_seconds={machine} machines={count} "
            f"work={work} corrected={fair} longest={slowest(work)[0]}")                # longest is last: a name can have a space
    print(f"::notice title=gate-seconds::{line}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(f"gate: {line}\n")
    return over_time(work, fair)


def over_time(work, fair=None):
    """The limit of 5 minutes. Over it is a fault to repair: said loud, and green, because red would hold the repair too and
    whoever comes next. It stops nothing and leaves out no test. Red is only work over TOO_SLOW, as before. The next session
    writes the item: CI cannot push to `main`. drift/ names the repo until the middle of its last checks is under the limit."""
    fair = work if fair is None else fair
    if work <= TOO_SLOW and fair <= NEAR:
        return 0
    name, secs = slowest(work)
    took = f"{fair // 60} min {fair % 60:02d} s" + (f" (measured {work // 60} min {work % 60:02d} s, corrected for a slow machine)" if work > fair else "")
    if work > TOO_SLOW:
        print(f"::error title=gate-time::The check took {work // 60} min of work: over {TOO_SLOW // 60} it is red. Slowest step: {name} ({secs} s)")
    if fair <= FAULT:
        if work <= TOO_SLOW:
            print(f"::warning title=gate-time::The check takes {took}, near the limit of {FAULT // 60}. Slowest step: {name} ({secs} s)")
    else:
        add = (f'python3 .agent/board.py add "Speed up the gate: {name}" --size S --done-when "gate takes under '
               f'{FAULT // 60} minutes, with the same tests"') if has_board() else f"add a backlog row: speed up the gate, step {name}"
        print(f"::error title=gate-time::FAULT TO REPAIR, it does not stop the merge: the check takes {took}, the limit is {FAULT // 60}. "
              + (f"The set-up took longest ({secs} s), not the tests: read its log, a slow download is gone in the next run. "
                 if name == "install" else f"Slowest step: {name} ({secs} s). ")
              + f"Next session: {add}. No test goes for it: {GUIDE}")
    return 1 if work > TOO_SLOW else 0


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
    want = missing_packages(profile())
    context = block + (f"\n\n{MISSING}: run `{want}` before the first check; without them the tests fail." if want else "")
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
    for f in git("ls-files", "-z", "--others", "--exclude-standard").split("\0"):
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
    skipped = []
    fails, notes, seconds = verify(base, ci=False, skipped=skipped)
    tries += 1
    if not fails:
        memory.write_text(json.dumps({"settled": tree_state(base)}), encoding="utf-8")
        if any(MISSING in s for s in skipped):
            print(json.dumps({"systemMessage": "guard: NOT verified here: " + ", ".join(skipped)}))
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
    base, data = base_ref(), data_folders(profile())
    lines = here()[:3] + [f"Commits on this branch: {git('rev-list', '--count', base + '..HEAD')}"]
    private = git("log", "--format=%h", base + "..HEAD", "--", *data).splitlines() if data else []
    lines += ["  " + (l.split(" ")[0] + " (a commit in the data folders)" if l.split(" ")[0] in private else l)
              for l in git("log", "--format=%h %s", "-5", base + "..HEAD").splitlines()]
    every = git("status", "--porcelain", "--no-renames", "--untracked-files=all").splitlines()
    dirty = git("status", "--porcelain", "--no-renames", "--", ".",
                *(f":(exclude,literal){d}" for d in data)).splitlines() if data else git("status", "--porcelain").splitlines()
    lines += [f"Not committed: {len(every if data else dirty)}"] + ["  " + l for l in dirty[:15]]
    text = f"--- state before the last compaction ({time.strftime('%Y-%m-%d %H:%M')}) ---\n" + "\n".join(lines) + "\n"
    (state_dir() / "handoff.md").write_text(text, encoding="utf-8")
    print("Keep in the summary: the item in work, what is proved and with which command, what is not proved, "
          "and the one next action.\n" + text)
    return 0


# ---------- command line ----------

def main(argv=None):
    p = argparse.ArgumentParser(prog="guard.py")
    p.add_argument("cmd", choices=["verify", "docs-check", "kind", "install", "split", "cell", "time", "here", "stop", "precompact"])
    p.add_argument("--seconds", type=int, help="with time: this number, not the clocks of the jobs")
    p.add_argument("--base")
    p.add_argument("--ci", action="store_true")
    a = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    os.chdir(git("rev-parse", "--show-toplevel"))
    if a.cmd in ("here", "stop", "precompact"):
        return {"here": start_hook, "stop": stop_hook, "precompact": precompact_hook}[a.cmd]()
    if a.cmd == "time":
        return time_job() if a.seconds is None else over_time(a.seconds)
    if a.cmd == "install":
        return install()
    base = base_ref(a.base)
    if a.cmd in ("split", "cell"):
        return {"split": split_job, "cell": cell_job}[a.cmd](base)
    if a.cmd == "kind":
        print("\n".join(f"{k}={'true' if v else 'false'}" for k, v in kind(base).items()))
        return 0
    if a.cmd == "docs-check":
        fails = docs_check(changed(base), profile())
        print("\n".join("FAIL docs: " + f for f in fails) or "docs: OK")
        return 1 if fails else 0
    skipped = []
    here_too = a.ci and os.environ.get("GATE_SPLIT") != "true" and kind(base)["code"]        # do the tests run on this machine?
    speed = yardstick() if here_too else []
    fails, notes, seconds = verify(base, a.ci, skipped)
    if a.ci:
        timings(seconds, slower(speed, yardstick() if here_too else []))
    for line in ["FAIL " + f for f in fails] + ["note: " + n for n in notes]:
        print(line)
    print("verify: " + ("FAIL" if fails else "OK") + (f", not run here: {', '.join(skipped)}" if skipped else "")
          + " · seconds " + json.dumps(seconds))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
