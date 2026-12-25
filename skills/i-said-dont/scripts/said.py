#!/usr/bin/env python3
"""Keep the limits a user states in chat, and check the work against them.

Python 3.8+ and git, nothing else. Everything is stored in .i-said-dont/ in
the project, which ignores itself, so it never shows up in the user's commits.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

STORE = ".i-said-dont"
SKIP_DIRS = {".git", STORE, "node_modules", ".venv", "__pycache__", ".pytest_cache"}  # not the user's work
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}
PATCH_FILE = re.compile(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+?)\s*$", re.M)

# A skill's description alone did not make the agent record limits, so this is said at session start.
REMINDER = """i-said-dont is active. When a user message says what must not happen or must stay as it is \
(don't touch X, only change Y, no comments, don't commit, in any language), load the i-said-dont skill and \
record that limit before your next edit or command, even if the task looks small. Run its script with: %s "%s\""""


class Problem(Exception):
    """Something the caller has to fix."""


# ---------- where things live ----------

def find_root(start):
    """The nearest folder that has rules or is a git repository, else start."""
    start = os.path.abspath(start)
    here = start
    while True:
        if os.path.isdir(os.path.join(here, STORE)) or os.path.exists(os.path.join(here, ".git")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            return start
        here = parent


def load(root):
    path = os.path.join(root, STORE, "rules.json")
    if not os.path.exists(path):
        return {"next": 1, "rules": [], "dropped": []}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(root, data):
    folder = os.path.join(root, STORE)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, ".gitignore"), "w", encoding="utf-8") as f:
        f.write("*\n")
    path = os.path.join(folder, "rules.json")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(path + ".tmp", path)


# ---------- paths ----------

def matches(path, pattern):
    """Gitignore-like: 'src/auth' covers the folder, '*.lock' matches anywhere."""
    pattern = pattern.replace("\\", "/")
    if pattern.startswith("./"):
        pattern = pattern[2:]
    anchored = "/" in pattern.rstrip("/")
    pattern = pattern.strip("/")
    out = ""
    i = 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif pattern.startswith("**", i):
            out += ".*"
            i += 2
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        elif pattern[i] == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    prefix = "" if anchored else "(?:.*/)?"
    flags = re.I if sys.platform in ("win32", "darwin") else 0
    return re.fullmatch(prefix + out + "(?:/.*)?", path, flags) is not None


def matches_any(path, patterns):
    return any(matches(path, p) for p in patterns)


def fingerprints(root, patterns):
    """Hash every file on disk that matches, including git-ignored ones like .env."""
    found = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            full = os.path.join(folder, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if matches_any(rel, patterns):
                try:
                    with open(full, "rb") as f:
                        found[rel] = hashlib.sha256(f.read()).hexdigest()
                except OSError:
                    found[rel] = "unreadable"
    return found


# ---------- snapshots, kept in a private git folder so the user's is untouched ----------

def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_DIR"] = os.path.join(root, STORE, "snapshots")
    env["GIT_WORK_TREE"] = root
    try:
        done = subprocess.run(
            ["git", "-c", "core.autocrlf=false", "-c", "core.quotepath=false",
             "-c", "advice.addEmbeddedRepo=false"] + list(args),
            cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        raise Problem("git is not installed or not on PATH")
    if done.returncode:
        raise Problem("git %s failed: %s" % (args[0], done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout.decode("utf-8", "replace")


def snapshot(root):
    if not os.path.isdir(os.path.join(root, STORE, "snapshots")):
        git(root, "init", "--quiet")
        info = os.path.join(root, STORE, "snapshots", "info")
        os.makedirs(info, exist_ok=True)
        with open(os.path.join(info, "exclude"), "w", encoding="utf-8") as f:
            f.write("".join(d + "/\n" for d in sorted(SKIP_DIRS)))
    git(root, "add", "-A")
    return git(root, "write-tree").strip()


def changed_files(root, old, new):
    out = git(root, "diff", "--no-renames", "--no-ext-diff", "--name-only", "-z", old, new)
    return [p for p in out.split("\0") if p]


def added_lines(root, old, new):
    """Yield (path, line number, text) for each line added between snapshots."""
    out = git(root, "diff", "--no-renames", "--no-ext-diff", "--no-textconv", "--no-color",
              "-U0", old, new)
    path, number, removed, added = None, 0, 0, 0
    for line in out.split("\n"):
        if removed and line.startswith("-"):
            removed -= 1
        elif added and line.startswith("+"):
            yield path, number, line[1:].rstrip("\r")
            number += 1
            added -= 1
        elif line.startswith("+++ "):
            path = line[4:].rstrip("\t").strip('"')
            path = path[2:] if path.startswith("b/") else path
        else:
            hunk = re.match(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            if hunk:
                removed = int(hunk.group(1) or 1)
                number = int(hunk.group(2))
                added = int(hunk.group(3) or 1)


# ---------- checking ----------

def broken_by(root, rule, now):
    """List what breaks this rule. now() returns the current snapshot."""
    kind = rule["kind"]
    if kind == "no-edit":
        before, after = rule["files"], fingerprints(root, rule["globs"])
        found = []
        for path in sorted(set(before) | set(after)):
            if path not in after:
                found.append(path + " was deleted")
            elif path not in before:
                found.append(path + " was created")
            elif before[path] != after[path]:
                found.append(path + " was changed")
        return found
    if kind == "only":
        return [p + " was changed, and it is outside the allowed files"
                for p in changed_files(root, rule["tree"], now()) if not matches_any(p, rule["globs"])]
    if kind == "no-text":
        pattern = re.compile(rule["pattern"])
        return ["%s:%d adds: %s" % (p, n, text.strip()[:120])
                for p, n, text in added_lines(root, rule["tree"], now())
                if (not rule["globs"] or matches_any(p, rule["globs"])) and pattern.search(text)]
    return []


def check_all(root, rules):
    cache = []

    def now():
        if not cache:
            cache.append(snapshot(root))
        return cache[0]

    return [(rule, broken_by(root, rule, now)) for rule in rules]


def describe(rule):
    detail = {"no-edit": "do not change: ", "only": "change only: ",
              "no-text": "do not add text matching: ", "no-run": "do not run: ",
              "by-hand": "no automatic check"}[rule["kind"]]
    if rule["kind"] in ("no-text", "no-run"):
        detail += rule["pattern"]
        if rule.get("globs"):
            detail += " in " + ", ".join(rule["globs"])
    elif rule["kind"] != "by-hand":
        detail += ", ".join(rule["globs"])
    return '#%d "%s" (%s)' % (rule["id"], rule["said"], detail)


# ---------- commands ----------

def cmd_add(root, args):
    data = load(root)
    rule = {"id": data["next"], "said": args.said, "at": time.strftime("%Y-%m-%d %H:%M")}
    if args.within and not args.no_text:
        raise Problem("--in only goes with --no-text")
    pattern = args.no_text or args.no_run
    if pattern:
        try:
            re.compile(pattern)
        except re.error as e:
            raise Problem("bad pattern %r: %s" % (pattern, e))
    save(root, data)  # creates the self-ignoring folder before any snapshot
    note = ""
    if args.no_edit:
        rule.update(kind="no-edit", globs=args.no_edit, files=fingerprints(root, args.no_edit))
        note = "\nWatching %d existing file(s)." % len(rule["files"])
        if not rule["files"]:
            note += " Nothing matches yet: check the path for a typo."
    elif args.only:
        rule.update(kind="only", globs=args.only, tree=snapshot(root))
    elif args.no_text:
        rule.update(kind="no-text", pattern=args.no_text, globs=args.within or [], tree=snapshot(root))
    elif args.no_run:
        rule.update(kind="no-run", pattern=args.no_run)
        note = "\nOnly the hook can enforce this. Without the plugin's hooks it is a reminder."
    else:
        rule.update(kind="by-hand")
    data["rules"].append(rule)
    data["next"] += 1
    save(root, data)
    print("Kept " + describe(rule) + note)
    return 0


def cmd_list(root, args):
    rules = load(root)["rules"]
    print("\n".join(describe(r) for r in rules) or "No rules.")
    return 0


def cmd_check(root, args):
    results = check_all(root, load(root)["rules"])
    if not results:
        print("No rules.")
        return 0
    bad = False
    for rule, found in results:
        if found:
            bad = True
            print("BROKEN       " + describe(rule))
            for item in found[:20]:
                print("             - " + item)
            if len(found) > 20:
                print("             - and %d more" % (len(found) - 20))
        elif rule["kind"] in ("by-hand", "no-run"):
            print("NOT CHECKED  " + describe(rule))
        else:
            print("KEPT         " + describe(rule))
    return 1 if bad else 0


def cmd_drop(root, args):
    data = load(root)
    rule = next((r for r in data["rules"] if r["id"] == args.id), None)
    if rule is None:
        raise Problem("there is no rule #%d" % args.id)
    data["rules"].remove(rule)
    data["dropped"].append({"id": rule["id"], "said": rule["said"], "lifted_by": args.quote,
                            "at": time.strftime("%Y-%m-%d %H:%M")})
    save(root, data)
    print('Dropped %s because the user said: "%s"' % (describe(rule), args.quote))
    return 0


# ---------- hooks ----------

def relative(root, cwd, path):
    full = os.path.realpath(os.path.join(cwd, path))
    try:
        rel = os.path.relpath(full, os.path.realpath(root)).replace(os.sep, "/")
    except ValueError:  # another drive on Windows
        return None
    return None if rel == ".." or rel.startswith("../") else rel


def before_tool(root, cwd, rules, event):
    tool = event.get("tool_name", "")
    given = event.get("tool_input") or {}
    command = given.get("command") or ""
    if tool in SHELL_TOOLS:
        return [r for r in rules if r["kind"] == "no-run" and re.search(r["pattern"], command)]
    if tool in EDIT_TOOLS:
        paths = [given.get("file_path") or given.get("notebook_path") or ""]
    elif tool == "apply_patch":  # Codex
        paths = PATCH_FILE.findall(command)
    else:
        return []
    paths = [p for p in (relative(root, cwd, p) for p in paths if p) if p]
    return [r for r in rules
            if (r["kind"] == "no-edit" and any(matches_any(p, r["globs"]) for p in paths))
            or (r["kind"] == "only" and any(not matches_any(p, r["globs"]) for p in paths))]


def cmd_hook(args):
    event = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    cwd = event.get("cwd") or os.getcwd()
    root = find_root(cwd)
    rules = load(root)["rules"]
    name = event.get("hook_event_name")
    if name == "SessionStart":
        print(REMINDER % (os.environ.get("SAID_PYTHON", "python3"), os.path.abspath(__file__).replace(os.sep, "/")))
        if rules:
            print("Limits the user set in this project, still in force:\n"
                  + "\n".join(describe(r) for r in rules))
    elif not rules:
        return 0
    elif name == "PreToolUse":
        hit = before_tool(root, cwd, rules, event)
        if hit:
            print("Blocked. The user set this limit:\n" + "\n".join(describe(r) for r in hit)
                  + "\nDo not look for a way around it. If the task cannot be done within it, "
                    "stop and ask the user.", file=sys.stderr)
            return 2
    elif name == "Stop" and not event.get("stop_hook_active"):
        broken = [(r, f) for r, f in check_all(root, rules) if f]
        if broken:
            print("Before you finish: the work breaks limits the user set.\n" + "\n".join(
                describe(r) + "".join("\n  - " + x for x in f[:10]) for r, f in broken)
                + "\nUndo only what you changed yourself. If the user made the change, or you "
                  "cannot tell, leave it and say so.", file=sys.stderr)
            return 2
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="said.py", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add", help="keep a limit the user stated")
    add.add_argument("said", help="the user's own words")
    how = add.add_mutually_exclusive_group(required=True)
    how.add_argument("--no-edit", nargs="+", metavar="PATH", help="these files must not change")
    how.add_argument("--only", nargs="+", metavar="PATH", help="nothing else may change")
    how.add_argument("--no-text", metavar="REGEX", help="no added line may match")
    how.add_argument("--no-run", metavar="REGEX", help="no shell command may match")
    how.add_argument("--by-hand", action="store_true", help="cannot be checked by a script")
    add.add_argument("--in", dest="within", nargs="+", metavar="PATH", help="limit --no-text to these files")
    sub.add_parser("list", help="show the limits in force")
    sub.add_parser("check", help="compare the work with the limits; exit 1 if one is broken")
    drop = sub.add_parser("drop", help="remove a limit the user lifted")
    drop.add_argument("id", type=int)
    drop.add_argument("--quote", required=True, help="the user's words that lifted it")
    sub.add_parser("hook", help="called by the agent's hooks, reads JSON on stdin")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "hook":
            return cmd_hook(args)
        commands = {"add": cmd_add, "list": cmd_list, "check": cmd_check, "drop": cmd_drop}
        return commands[args.cmd](find_root(os.getcwd()), args)
    except (Problem, ValueError, OSError) as e:
        print("i-said-dont: %s" % e, file=sys.stderr)
        return 1 if args.cmd == "hook" else 2


if __name__ == "__main__":
    sys.exit(main())
