"""Check the Git index (or all reachable committed trees) before public distribution.

Heuristics flag candidate files without printing any matching lines. Review findings manually.
"""

import argparse
import hashlib
import io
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


# Manually reviewed screenshots from the isolated demo. Re-review any changed image.
SCREENSHOTS = {
    "docs/images/clients.png": "a8e4b1646c3561d3ecfda7d59eec183b2df6e120373db9a4317bac85edd282e2",
    "docs/images/printers.png": "4aa18b5b727fa0c54fe212c7816f777db121e87e612fb0531880767f4be03065",
}


def inspect(name, data):
    if name in SCREENSHOTS and hashlib.sha256(data).hexdigest() == SCREENSHOTS[name]:
        return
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
    snapshots = [(rev, dict(entries(rev))) for rev in revs]
    ids = {oid for _, tree in snapshots for oid in tree.values()}
    stream = io.BytesIO(
        subprocess.check_output(
            ["git", "cat-file", "--batch"], input="".join(oid + "\n" for oid in ids).encode()
        )
    )
    blobs = {}
    for _ in ids:
        oid, kind, size = stream.readline().split()
        if kind != b"blob":
            raise SystemExit("Unexpected Git object type")
        blobs[oid.decode()] = stream.read(int(size))
        if stream.read(1) != b"\n":
            raise SystemExit("Incomplete Git object")
    for rev, files in snapshots:
        for name, oid in files.items():
            if (name, oid) in seen:
                continue
            seen.add((name, oid))
            data = blobs[oid]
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
