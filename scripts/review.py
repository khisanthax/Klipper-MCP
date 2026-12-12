"""Check the Git index (or all reachable committed trees) before public distribution.

Heuristics flag candidate files without printing any matching lines. Review findings manually.
"""

import argparse
import posixpath
import re
import subprocess
from pathlib import PurePosixPath
from urllib.parse import unquote

RECORDS = "AGENTS LOGBOOK ROADMAP ARCHITECTURE DECISIONS TEST_PLAN CAPABILITY_MATRIX KNOWN_ISSUES CHANGELOG REVIEW_REPORT".split()
PATTERNS = {
    "LAN address": rb"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2[0-9]|3[01]))\.\d{1,3}\.\d{1,3}\b",
    "home path": rb"(?i)(?:[a-z]:[\\/]users[\\/]|/home/|(?<![\w])/Users/)[\w.-]+",
    "key": rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----",
    "embedded credentials": rb"https?://[^/\s:@]+:[^/\s@]+@",
    "token": rb"(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{24,}",
    "credential assignment": rb"(?i)(?:api[_-]?key|access[_-]?token|password|secret)\s*['"
    + b'"'
    + rb"]?\s*[:=]\s*['"
    + b'"'
    + rb"]?[a-z0-9_/-]{16,}",
}


def git(*args):
    return subprocess.check_output(["git", *args])


def inspect(name, data):
    path = PurePosixPath(name)
    if (
        path.parts[0] in {"local", "backups", ".venv"}
        or path.name in {"printers.json", ".env", "matrix.csv", "fleet.json", "qualification.json"}
        or path.suffix in {".log", ".cfg", ".pem", ".key", ".gcode"}
    ):
        yield "private artifact"
    if b"\x00" in data:
        yield "binary file"
    for flag, pattern in PATTERNS.items():
        if re.search(pattern, data):
            yield flag


def entries(rev):
    command = ("ls-tree", "-rz", rev) if rev else ("ls-files", "--stage", "-z")
    for entry in git(*command).decode().strip("\x00").split("\x00"):
        if not entry:
            continue
        info, name = entry.split("\t", 1)
        yield name, info.split()[2 if rev else 1]


def check(history=False):
    revs = [None]
    if history:
        revs += git("rev-list", "--all").decode().splitlines()
    failures = set()
    seen = set()
    for rev in revs:
        files = dict(entries(rev))
        for name, oid in files.items():
            if (name, oid) in seen:
                continue
            seen.add((name, oid))
            data = git("cat-file", "blob", oid)
            for flag in inspect(name, data):
                failures.add(f"{name} ({flag})")
            if rev is None and name.endswith(".md"):
                for dest in re.findall(r"\]\(([^)#]+)", data.decode()):
                    if (
                        "://" not in dest
                        and posixpath.normpath(PurePosixPath(name).parent / unquote(dest)) not in files
                    ):
                        failures.add(f"{name} (broken local link to {dest})")
        if rev is None:
            readme = git("show", ":README.md").decode()
            for record in RECORDS:
                if f"]({record}.md)" not in readme:
                    failures.add(f"Missing README link for {record}")
    if failures:
        raise SystemExit("\n".join(sorted(failures)))
    print(f"Checked {len(seen)} file revisions across the index and {len(revs) - 1} commits.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--history", action="store_true")
    check(parser.parse_args().history)
