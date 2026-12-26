#!/usr/bin/env python3
"""The release of a repo. From apcanario/toolkit release/: change it there, not here. Python 3.11+, standard library.

    release.py open --bump minor|--version x.y.z [--dry-run]   changelog, versions, Play notes, branch, pull request
    release.py notes [--version x.y.z] [--play] [--out FILE]   the notes of one version; default: [Unreleased]
    release.py convert                                        add [Unreleased] to a changelog that has none
    release.py listing                                        Play length and image checks of fastlane/metadata/android
    release.py plan [--code]                                  what the workflow builds (key=value lines)
    release.py part                                           one smoke part of the gate, named in GATE_PART
    release.py screen <png>                                   fail when a screen picture is blank

Settings: [release] in .agent/profile.toml (toolkit release/README.md).
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tomllib
import zlib

# in the repo -> in toolkit release/. template/tasks.py copies them; drift/ compares them.
FILES = {"scripts/release/release.py": "release.py", "scripts/release/pwa.mjs": "pwa.mjs",
         "scripts/release/smoke.sh": "smoke.sh", ".github/workflows/release.yml": "release.yml"}
HEAD = "## [Unreleased]"
LIMITS = {"title.txt": 30, "short_description.txt": 80, "full_description.txt": 4000}
NOTES_LIMIT = 500
IMAGES = {"icon": (512, 512), "featureGraphic": (1024, 500)}
BUILT_IN = ("Project template updated to ",)          # written by template/tasks.py: not news for a user
VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")
CODE_LINE = re.compile(r"(?m)^([ \t]*versionCode[ \t]*=?[ \t]*)(\d+)([ \t]*(?://.*)?)$")
NAME_LINE = re.compile(r"(?m)^([ \t]*versionName[ \t]*=?[ \t]*)([\"'])([^\"'$]*)([\"'])")


CONSTANT = re.compile(r"(?m)^([ \t]*(?:export )?(?:const |let )?VERSION[ \t]*=[ \t]*)([\"'])([^\"'$]*)([\"'])")


COMMENT = re.compile(r"<!--.*?-->", re.S)


class Stop(Exception):
    """One plain line for the person who ran it."""


def read(path):
    try:
        return pathlib.Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def write(path, text):
    """read() gives \\n for each line end. A file with more CRLF than LF gets CRLF again, so its diff is only what changed."""
    old = path.read_bytes() if path.is_file() else b""
    if old.count(b"\r\n") * 2 > old.count(b"\n"):
        text = text.replace("\n", "\r\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


# ---------- settings ----------

def settings(root):
    """[release] of the profile, with what the folder says for each key that is not there."""
    try:
        profile = tomllib.loads(read(root / ".agent" / "profile.toml"))
    except tomllib.TOMLDecodeError as e:
        raise Stop(f".agent/profile.toml is not valid TOML: {e}") from e
    have = profile.get("release", {})
    if not isinstance(have, dict):
        raise Stop("[release] in .agent/profile.toml is not a table")
    android = have.get("android", "android" if (root / "android" / "app").is_dir() else "")
    found = [n for n in ("package.json", f"{android}/app/build.gradle", f"{android}/app/build.gradle.kts")
             if (root / n).is_file()]
    try:                                              # a release by default: a [release] table, or a version somewhere
        versioned = bool(android) or (root / "android").is_dir() or "version" in json.loads(read(root / "package.json") or "{}")
    except (ValueError, TypeError):
        versioned = False
    return {"enabled": have.get("enabled", profile.get("type") != "data" and ("release" in profile or versioned)),
            "versions": have.get("versions", found), "android": android, "build": have.get("build", ""),
            "upload": have.get("upload", False), "track": have.get("track", "internal"),
            "code_base": have.get("code_base"),
            "changelog": profile.get("paths", {}).get("changelog") or "docs/CHANGELOG.md",
            "next": profile.get("paths", {}).get("next") or "docs/NEXT.md"}


def gradle_file(root, cfg):
    for name in ("build.gradle", "build.gradle.kts"):
        if cfg["android"] and (root / cfg["android"] / "app" / name).is_file():
            return root / cfg["android"] / "app" / name
    return None


# ---------- the changelog ----------

def structure(text):
    """The lines, with comments and code fences emptied: what is in them is no heading. The line numbers stay."""
    lines = COMMENT.sub(lambda m: "\n" * m.group().count("\n"), text).splitlines()
    fence = None
    for i, line in enumerate(lines):
        mark = re.match(r"[ \t]*(```|~~~)", line)
        if fence or mark:
            lines[i] = ""
        if fence and mark and mark.group(1) == fence:
            fence = None
        elif not fence and mark:
            fence = mark.group(1)
    return lines + [""] * (len(text.splitlines()) - len(lines))


def section_end(lines, start):
    """A section ends at the next `##` or `#` heading, or where a table starts (groovebox keeps one row per change)."""
    for i in range(start, len(lines)):
        if re.match(r"#{1,2}\s", lines[i]):
            return i
        if lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"\|[\s:|-]+\|\s*$", lines[i + 1]):
            return i
    return len(lines)


def heading(lines, version=None):
    want = r"##\s+\[?Unreleased\]?\s*$" if version is None else \
        rf"##\s+\[?v?{re.escape(version)}\]?(?=$|\s)"
    return next((i for i, l in enumerate(lines) if re.match(want, l, re.I)), None)


def section(text, version=None):
    lines, shape = text.splitlines(), structure(text)
    at = heading(shape, version)
    if at is None:
        raise Stop(f"the changelog has no {'[Unreleased]' if version is None else '[' + version + ']'} section"
                   + (" (run `release.py convert`)" if version is None else ""))
    return COMMENT.sub("", "\n".join(lines[at + 1:section_end(shape, at + 1)])).strip()


def blocks(body):
    """The facts of a section, in order: each bullet with its wrapped lines, and each paragraph. Headings are not facts."""
    out, open_ = [], False
    for line, shape in zip(body.splitlines(), structure(body)):      # code in a fence is not a fact
        if not shape.strip() or re.match(r"#{1,6}\s", shape):
            open_ = False
        elif re.match(r"\s*([-*+]|\d+\.)\s", line):
            out.append(line.strip())
            open_ = True
        elif open_:
            out[-1] += " " + line.strip()
        else:
            out.append(line.strip())
            open_ = True
    return [b for b in out if not any(mark in b for mark in BUILT_IN)]


def public(body):
    """The section without headings that have nothing left under them, and without the toolkit's own lines."""
    keep, head = [], None
    for line, shape in zip(body.splitlines(), structure(body)):
        if re.match(r"#{3,6}\s", shape):
            head = line
        elif line.strip() and not any(mark in line for mark in BUILT_IN):
            if head:
                keep += ([""] if keep else []) + [head]
                head = None
            keep.append(line)
    return "\n".join(keep)


def plain(block):
    text = re.sub(r"^([-*+]|\d+\.)\s+", "", block)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"\*\*|__|`", "", text).strip()


def play_text(body, limit=NOTES_LIMIT):
    """Whole facts, in order, as many as fit. A first fact that is too long gives its whole sentences, never a part."""
    facts = [plain(b) for b in blocks(body)]
    if not facts:
        raise Stop("[Unreleased] is empty: write what a user notices, then run it again")
    out = ""
    for fact in facts:
        more = (out + "\n" if out else "") + "- " + fact
        if len(more) <= limit:
            out = more
    if not out:
        for sentence in re.split(r"(?<=[.!?])\s+", facts[0]):
            more = (out + " " if out else "- ") + sentence
            if len(more) > limit:
                break
            out = more
    if not out:
        raise Stop(f"the first line of the notes has a sentence over {limit} characters: make it shorter")
    return out


def notes(root, cfg, version=None):
    body = public(section(read(root / cfg["changelog"]), version))
    if not blocks(body):
        raise Stop(f"[{version or 'Unreleased'}] is empty: write what a user notices, then run it again")
    return body


def convert(text):
    """The one standard form is Keep a Changelog. The other forms keep their history as it is, under a new head."""
    lines, shape = text.splitlines(), structure(text)
    if heading(shape) is not None:
        return text
    at = next((i for i, l in enumerate(shape) if l.startswith("## ")), None)
    table = section_end(shape, 1 if lines and lines[0].startswith("# ") else 0)
    at = min(i for i in (at, table, len(lines)) if i is not None)
    before = "\n".join(lines[:at]).rstrip()
    after = "\n".join(lines[at:])
    return "\n\n".join(p for p in (before or "# Changelog", HEAD, after) if p) + "\n"


def cut(text, version, date):
    lines = text.splitlines()
    at = heading(structure(text))
    lines[at:at + 1] = [HEAD, "", f"## [{version}] - {date}"]
    return "\n".join(lines) + "\n"


# ---------- versions ----------

def number(version):
    hit = VERSION.fullmatch(version or "")
    if not hit:
        raise Stop(f"'{version}' is not a version x.y.z")
    return tuple(int(x) for x in hit.groups())


def json_version(name, text):
    try:
        return json.loads(text)["version"]
    except (ValueError, KeyError, TypeError) as e:
        raise Stop(f'{name} has no "version": add it, or take the file out of [release].versions') from e


def current(root, cfg):
    """The version of the first JSON file, else of a VERSION constant, else of build.gradle, else of the changelog."""
    for name in cfg["versions"]:
        if name.endswith(".json"):
            return json_version(name, read(root / name))
    for name in cfg["versions"]:
        hit = None if name.endswith((".gradle", ".gradle.kts")) else CONSTANT.search(read(root / name))
        if hit:
            return hit.group(3)
    for name in cfg["versions"]:
        hit = NAME_LINE.search(read(root / name))
        if hit and re.fullmatch(r"\d+(\.\d+){0,2}", hit.group(3)):
            return ".".join((hit.group(3).split(".") + ["0", "0"])[:3])
    found = re.findall(r"(?m)^##\s+\[?v?(\d+\.\d+(?:\.\d+)?)\]?(?=\s|$)", read(root / cfg["changelog"]))
    return ".".join((found[0].split(".") + ["0"])[:3]) if found else "0.0.0"


def bump(version, kind):
    major, minor, patch = number(version)
    return {"major": f"{major + 1}.0.0", "minor": f"{major}.{minor + 1}.0",
            "patch": f"{major}.{minor}.{patch + 1}"}[kind]


def code_of(root, cfg, version):
    """versionCode: the number in build.gradle; where the build computes it, a number from the version."""
    path = gradle_file(root, cfg)
    hit = CODE_LINE.search(read(path)) if path else None
    if hit:
        return int(hit.group(2))
    base = cfg["code_base"]
    if base is None and path and "GITHUB_RUN_NUMBER" in read(path):
        raise Stop(f"{path.relative_to(root).as_posix()} takes versionCode from GITHUB_RUN_NUMBER: set [release].code_base "
                   "above the highest versionCode that a workflow of this repo has made (release/README.md)")
    major, minor, patch = number(version)
    code = (base or 0) + major * 1_000_000 + minor * 1000 + patch
    if minor > 999 or patch > 999 or code > 2_100_000_000:
        raise Stop(f"{version} gives no versionCode: keep minor and patch under 1000, the sum under 2,100,000,000")
    return code


def name_from_run(root, cfg):
    """A versionName that holds the run number: users would read "0.2.0+3000". Return (file, line number, line) or None.

    release.yml gives the build the versionCode as GITHUB_RUN_NUMBER, so the number is not small and not a run."""
    path = gradle_file(root, cfg)
    if not path:
        return None
    lines = [(n, l) for n, l in enumerate(read(path).splitlines(), 1) if not l.lstrip().startswith(("//", "*", "/*"))]
    tainted, grew = {"GITHUB_RUN_NUMBER", "VERSION_CODE"}, True
    while grew:                                       # a value that is made from the run number, in any number of steps
        grew = False
        for _, line in lines:
            made = re.match(r"\s*(?:def|val|var|int|long|String|Integer)?\s*(\w+)\s*(?::\s*\w+\s*)?=(?!=)\s*(.+)", line)
            if made and made.group(1) not in tainted and made.group(1) not in ("versionName", "versionCode") \
                    and any(re.search(rf"\b{re.escape(t)}\b", made.group(2)) for t in tainted):
                tainted.add(made.group(1))
                grew = True
    tainted.add("versionCode")
    for n, line in lines:
        value = re.match(r"\s*versionName\b\s*=?\s*(.+)", line)
        if value and any(re.search(rf"\b{re.escape(t)}\b", value.group(1)) for t in tainted):
            return path.relative_to(root).as_posix(), n, line.strip()
    return None


SIGNING = ("ANDROID_KEYSTORE_B64", "ANDROID_KEYSTORE_PASSWORD", "ANDROID_KEY_ALIAS", "ANDROID_KEY_PASSWORD")


def signing_note(root, cfg, dry):
    """One line when release.yml will not sign. It reads the names of the repo's secrets, never a value."""
    if not cfg["android"]:
        return ""
    argv = ["gh", "api", "repos/{owner}/{repo}/actions/secrets", "--paginate", "--jq", ".secrets[].name"]
    if dry:
        print("would run: " + " ".join(argv) + "  (the names of the secrets, no value)", flush=True)
        return ""
    print("run: " + " ".join(argv), flush=True)
    try:
        got = subprocess.run([shutil.which("gh") or "gh", *argv[1:]], cwd=root, capture_output=True, text=True,
                             encoding="utf-8", stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        got = None
    four = ", ".join(SIGNING)
    if got is None or got.returncode:
        return (f"note: the names of this repo's secrets could not be read. release.yml signs only with {four}; "
                "when one is not there: no signed bundle: secrets missing")
    names = set(got.stdout.split())
    missing = [n for n in SIGNING if n not in names]
    if not missing:
        return ""
    other = sorted(n for n in names if re.search(r"KEY|STORE|ALIAS|SIGN", n) and n not in SIGNING)
    return (f"note: no signed bundle: secrets missing: {', '.join(missing)}. release.yml reads these four names and no "
            "other; the release is made, the bundle is not signed"
            + (f". This repo has {', '.join(other)}: save the same values again under the four names (Settings, Secrets "
               "and variables, Actions; a value cannot be read or copied)" if other else ""))


def with_version(name, text, version):
    """Return the file with the new version, or None when a Gradle build computes it."""
    if name.endswith(".json"):
        old = json_version(name, text)
        data = json.loads(text)
        data["version"] = version
        if name.endswith("package-lock.json") and "" in data.get("packages", {}):
            data["packages"][""]["version"] = version
        new, count = re.subn(rf'("version"\s*:\s*"){re.escape(old)}(")', rf"\g<1>{version}\g<2>", text,
                             count=2 if name.endswith("package-lock.json") else 1)
        return new if count and json.loads(new) == data else json.dumps(data, indent=2) + "\n"
    if not name.endswith((".gradle", ".gradle.kts")):          # a source file: `export const VERSION = "1.2.3"`
        new, count = CONSTANT.subn(lambda m: f"{m.group(1)}{m.group(2)}{version}{m.group(4)}", text)
        if not count:
            raise Stop(f"{name}: no line `VERSION = \"x.y.z\"` to set")
        return new
    new, codes = CODE_LINE.subn(lambda m: f"{m.group(1)}{int(m.group(2)) + 1}{m.group(3)}", text)
    new, names = NAME_LINE.subn(lambda m: f"{m.group(1)}{m.group(2)}{version}{m.group(4)}", new)
    return new if codes or names else None


def locales(root):
    base = root / "fastlane" / "metadata" / "android"
    return sorted(p.name for p in base.iterdir() if p.is_dir()) if base.is_dir() else []


# ---------- open ----------

def changes(root, cfg, version, date):
    """Every file that the release pull request writes: {name: text}. Nothing is written here."""
    log = read(root / cfg["changelog"])
    body = notes(root, cfg)
    if heading(structure(log), version) is not None:
        raise Stop(f"the changelog has [{version}] already")
    out = {cfg["changelog"]: cut(log, version, date)}
    names = list(cfg["versions"])
    if "package.json" in names and (root / "package-lock.json").is_file():
        names.append("package-lock.json")
    for name in names:
        if not (root / name).is_file():
            raise Stop(f"[release].versions names {name}, which does not exist")
        new = with_version(name, read(root / name), version)
        if new is not None:
            out[name] = new
    if cfg["android"]:
        gradle = gradle_file(root, cfg)
        key = gradle.relative_to(root).as_posix() if gradle else None
        hit = CODE_LINE.search(out.get(key) or read(gradle or ""))
        code = int(hit.group(2)) if hit else code_of(root, cfg, version)
        for locale in locales(root) or ["en-US"]:
            out[f"fastlane/metadata/android/{locale}/changelogs/{code}.txt"] = play_text(body) + "\n"
    # without a board, the guard asks for a hand-off line too
    if not (root / "backlog").is_dir():
        line = f"Release {version}: its pull request is open. Pedro's merge of it releases it.\n"
        old = read(root / cfg["next"]) or "# Next\n"
        first, _, rest = old.partition("\n")
        out[cfg["next"]] = f"{first}\n\n{line}{rest}" if first.startswith("#") else f"{line}\n{old}"
    return out, body


def shell(argv, root, dry, stdin=None):
    print(("would run: " if dry else "run: ") + " ".join(argv) + (f" <<< {stdin}" if stdin else ""), flush=True)
    if dry:
        return ""
    got = subprocess.run([shutil.which(argv[0]) or argv[0], *argv[1:]], cwd=root, input=stdin,
                         capture_output=True, text=True, encoding="utf-8")
    if got.returncode:
        raise Stop(f"{' '.join(argv[:3])} failed: {(got.stderr or got.stdout).strip()[-400:]}")
    return got.stdout.strip()


def target(root, cfg, version, kind):
    """The version to release: the one asked for, or a bump. It is above the one that the repo has."""
    have = current(root, cfg)
    version = version or bump(have, kind)
    if number(version) <= number(have):
        raise Stop(f"{version} is not above {have}, which the repo has")
    return version


def pull_request(root, version, body, dry):
    text = f"Merge of this pull request releases {version}.\n\n{body}\n"
    payload = json.dumps({"title": f"Release {version}", "head": f"release/v{version}", "base": "main", "body": text})
    url = shell(["gh", "api", "repos/{owner}/{repo}/pulls", "--method", "POST", "--input", "-",
                 "--jq", ".html_url"], root, dry, payload)
    if url:
        print(url)


def open_release(root, asked, kind, date, dry):
    """Versions are read from origin/main, never from the branch that a run before this one left."""
    if not dry and shell(["git", "status", "--porcelain"], root, False):
        raise Stop("the working tree is not clean")
    shell(["git", "fetch", "origin", "main"], root, dry)
    before = None if dry else (shell(["git", "branch", "--show-current"], root, False) or
                               shell(["git", "rev-parse", "HEAD"], root, False))
    shell(["git", "switch", "--detach", "origin/main"], root, dry)
    branch, done = None, False
    try:
        cfg = settings(root)
        if not cfg["enabled"]:
            raise Stop("this repo has no release ([release].enabled = false, or type = \"data\")")
        version = target(root, cfg, asked, kind)
        bad = name_from_run(root, cfg)
        if bad:
            raise Stop(f"{bad[0]}:{bad[1]}: versionName is made from the run number or the versionCode, so the release would "
                       f"be named \"{version}+<number>\" in the store.\n    the line: {bad[2]}\n    write:    "
                       f"versionName \"{current(root, cfg)}\"   (release.py sets it; the build number belongs in versionCode alone)")
        note = signing_note(root, cfg, dry)
        if note:
            print(note, flush=True)
        name = f"release/v{version}"
        if not dry and shell(["git", "ls-remote", "--heads", "origin", name], root, False):
            print(f"{name} is on origin already: only the pull request is made")
            shell(["git", "fetch", "origin", name], root, False)
            log = shell(["git", "show", f"FETCH_HEAD:{cfg['changelog']}"], root, False)
            pull_request(root, version, public(section(log, version)), False)
            return
        if not dry and shell(["git", "branch", "--list", name], root, False):
            raise Stop(f"the branch {name} is here but not on origin: push it, or delete it with `git branch -D {name}`")
        out, body = changes(root, cfg, version, date)
        branch = name
        shell(["git", "switch", "-c", branch], root, dry)
        for path_name, text in out.items():
            print(("would write: " if dry else "write: ") + path_name)
            if not dry:
                write(root / path_name, text)
        shell(["git", "add", "--", *out], root, dry)
        shell(["git", "commit", "-m", f"Release {version}"], root, dry)
        shell(["git", "push", "-u", "origin", branch], root, dry)
        done = True
        pull_request(root, version, body, dry)
        if dry:
            print("dry run: nothing was changed")
    except Stop as e:
        if done:
            raise Stop(f"{e}\n{branch} is pushed: run the same command again, it makes only the pull request") from e
        raise
    finally:
        if not dry and not branch:                      # nothing was made: leave the repo as it was
            shell(["git", "switch", "-q", before], root, False)


# ---------- the store listing ----------

def size_of(path):
    """Width and height of a PNG or a JPEG."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    i = 2
    while data[:2] == b"\xff\xd8" and i + 9 < len(data):
        marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    return None


def listing(root, full=False):
    """full: what an upload needs, so each text must be there."""
    bad = []
    base = root / "fastlane" / "metadata" / "android"
    for locale in locales(root):
        for name, limit in LIMITS.items():
            text = read(base / locale / name).strip()
            where = f"fastlane/metadata/android/{locale}/{name}"
            if len(text) > limit:
                bad.append(f"{where}: {len(text)} characters, Play takes {limit}")
            if full and not text:
                bad.append(f"{where}: empty")
        for path in sorted((base / locale / "changelogs").glob("*.txt")):
            count = len(read(path).strip())
            if count > NOTES_LIMIT:
                bad.append(f"{path.relative_to(root).as_posix()}: {count} characters, Play takes {NOTES_LIMIT}")
        for stem, want in IMAGES.items():
            for path in sorted((base / locale / "images").glob(stem + ".*")):
                got = size_of(path)
                if got != want:
                    bad.append(f"{path.relative_to(root).as_posix()}: "
                               f"{'not a PNG or JPEG' if got is None else '%dx%d' % got}, Play takes {want[0]}x{want[1]}")
    return bad


def check_listing(root, cfg):
    bad = listing(root, full=bool(cfg["upload"]))
    if cfg["enabled"] and heading(structure(read(root / cfg["changelog"]))) is None:
        bad.append(f"{cfg['changelog']} has no [Unreleased] section (run `release.py convert`)")
    print("\n".join(bad) or f"release: OK ({len(locales(root))} listing locales)")
    return 1 if bad else 0


# ---------- the workflow ----------

def plan(root, cfg):
    version = current(root, cfg)
    package = json.loads(read(root / "package.json") or "{}")
    build = cfg["build"]
    if not build and "sync" in package.get("scripts", {}) and cfg["android"]:
        build = "npm run sync"
    elif not build:
        build = "npm run build" if "build" in package.get("scripts", {}) else ""
        if cfg["android"] and (root / "node_modules" / "@capacitor" / "cli").is_dir() or \
                cfg["android"] and "@capacitor/cli" in {**package.get("dependencies", {}), **package.get("devDependencies", {})}:
            build = (build + " && " if build else "") + "npx cap sync android"
    gradle = read(gradle_file(root, cfg) or "")
    app = re.search(r"(?m)^\s*applicationId\s*=?\s*[\"']([\w.]+)[\"']", gradle)
    return {"release": "true" if cfg["enabled"] else "false", "version": version,
            "code": str(code_of(root, cfg, version)) if cfg["android"] else "",
            "android": cfg["android"], "app_id": app.group(1) if app else "", "build": build,
            "upload": "true" if cfg["upload"] else "false", "track": cfg["track"]}


# ---------- the gate part ----------

def part(root, cfg):
    name = os.environ.get("GATE_PART", "release")
    if name == "release":
        return check_listing(root, cfg)
    return subprocess.run([shutil.which("npm") or "npm", "run", name], cwd=root).returncode


# ---------- the screen of the emulator ----------

def pixels(path):
    """Rows of a screencap PNG (8 bits, RGB or RGBA, not interlaced) as lists of colour tuples."""
    data = pathlib.Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Stop(f"{path}: not a PNG")
    at, idat, head = 8, b"", None
    while at < len(data):
        length, kind = struct.unpack(">I4s", data[at:at + 8])
        chunk = data[at + 8:at + 8 + length]
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat += chunk
        at += 12 + length
    width, height, depth, colour, _, _, interlace = head
    if depth != 8 or colour not in (2, 6) or interlace:
        raise Stop(f"{path}: a PNG form that this check does not read")
    step, raw = (3 if colour == 2 else 4), zlib.decompress(idat)
    stride, prev, rows = width * step, bytearray(width * step), []
    for y in range(height):
        kind, row = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a, b, c = row[i - step] if i >= step else 0, prev[i], prev[i - step] if i >= step else 0
            if kind == 1:
                row[i] = (row[i] + a) & 255
            elif kind == 2:
                row[i] = (row[i] + b) & 255
            elif kind == 3:
                row[i] = (row[i] + (a + b) // 2) & 255
            elif kind == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = row
        rows.append([bytes(row[x:x + 3]) for x in range(0, stride, step)])
    return rows


def blank(rows):
    """The share of the most frequent colour, the bars at the top and the bottom left out."""
    height = len(rows)
    inner = [p for row in rows[height // 12:height - height // 10] for p in row[::4]]
    counts = {}
    for p in inner:
        counts[p] = counts.get(p, 0) + 1
    return max(counts.values()) / len(inner)


# ---------- command line ----------

def main(argv=None):
    p = argparse.ArgumentParser(prog="release.py", description=__doc__.splitlines()[0])
    p.add_argument("--repo", default=".", type=pathlib.Path)
    sub = p.add_subparsers(dest="command", required=True)
    o = sub.add_parser("open")
    group = o.add_mutually_exclusive_group(required=True)
    group.add_argument("--version")
    group.add_argument("--bump", choices=("patch", "minor", "major"))
    o.add_argument("--date", default=datetime.date.today().isoformat())
    o.add_argument("--dry-run", action="store_true")
    n = sub.add_parser("notes")
    n.add_argument("--version")
    n.add_argument("--play", action="store_true")
    n.add_argument("--out")
    for name in ("convert", "listing", "part"):
        sub.add_parser(name)
    sub.add_parser("plan").add_argument("--code", action="store_true")
    sub.add_parser("screen").add_argument("png")
    a = p.parse_args(argv)
    root = a.repo.resolve()
    try:
        if a.command == "screen":
            share = blank(pixels(a.png))
            print(f"screen: {share:.1%} of the picture is one colour")
            return 1 if share > 0.995 else 0
        cfg = settings(root)
        if a.command == "open":
            open_release(root, a.version, a.bump, a.date, a.dry_run)
        elif a.command == "notes":
            text = notes(root, cfg, a.version)
            text = play_text(text) if a.play else text
            if a.out:
                pathlib.Path(a.out).write_bytes((text + "\n").encode("utf-8"))
            else:
                print(text)
        elif a.command == "convert":
            log = root / cfg["changelog"]
            new = convert(read(log))
            print(f"{cfg['changelog']}: " + ("has [Unreleased]" if new == read(log) else "added [Unreleased]"))
            write(log, new)
        elif a.command == "listing":
            return check_listing(root, cfg)
        elif a.command == "plan":
            got = plan(root, cfg)
            print(got["code"] if a.code else "\n".join(f"{k}={v}" for k, v in got.items()))
        elif a.command == "part":
            return part(root, cfg)
    except (Stop, OSError, ValueError, KeyError) as e:
        print(f"release: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
