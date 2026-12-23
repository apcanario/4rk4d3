#!/usr/bin/env python3
"""The guard of one repo. Copied from apcanario/toolkit guard/: change it there, not here. Standard library, Python 3.11+.

    guard.py verify [--base <ref>] [--ci]   docs, files, board, secrets, workflows, row gate; exit 1 on a failure
    guard.py docs-check [--base <ref>]      only the docs check
    guard.py kind [--base <ref>]            code=true|false and workflows=true|false, for the workflow
    guard.py install                        CI: the npm and pip packages and the browser that the row gate needs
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
              ".copier-answers.yml", ".gitleaks.toml", ".gitleaksignore")     # files that no build reads
MISSING = "packages missing"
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
            run(folder, "npx", *browser)
    if os.path.isfile("requirements.txt"):
        run(".", "pip", "install", "-r", "requirements.txt")
        if re.search(r"(?mi)^\s*(pytest-)?playwright\b", read("requirements.txt")):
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
        left = None if ci else max(5, LIMIT - (time.time() - start))
        out, proc = command([sys.executable, ".agent/gate.py", "run", "--base", base], left)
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
    step("files", files_check)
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
    p.add_argument("cmd", choices=["verify", "docs-check", "kind", "install", "time", "here", "stop", "precompact"])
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
    if a.cmd == "install":
        return install()
    base = base_ref(a.base)
    if a.cmd == "kind":
        print("\n".join(f"{k}={'true' if v else 'false'}" for k, v in kind(base).items()))
        return 0
    if a.cmd == "docs-check":
        fails = docs_check(changed(base), profile())
        print("\n".join("FAIL docs: " + f for f in fails) or "docs: OK")
        return 1 if fails else 0
    skipped = []
    fails, notes, seconds = verify(base, a.ci, skipped)
    if a.ci:
        timings(seconds)
    for line in ["FAIL " + f for f in fails] + ["note: " + n for n in notes]:
        print(line)
    print("verify: " + ("FAIL" if fails else "OK") + (f", not run here: {', '.join(skipped)}" if skipped else "")
          + " · seconds " + json.dumps(seconds))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
