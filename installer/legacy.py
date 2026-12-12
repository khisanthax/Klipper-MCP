"""Copy and check a trusted predecessor checkout without executing its code."""

import argparse
import ast
import json
import re
import tempfile
from pathlib import Path

from .migrate import audit, manifest, stage
from .profiles import parse

MARKER = ".klipper-migrated"


def history_defaults(source):
    """Read only two known literal patterns used before profile-based history routes."""
    tree = ast.parse(source.read_text(encoding="utf-8-sig"))
    func = next((n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "history"), None)
    if func is None:
        raise ValueError("Cannot identify the predecessor history adapter.")
    defaults = {}
    for node in ast.walk(func):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and len(node.args) == 2
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == "history_host"
            and isinstance(node.args[1], ast.Constant)
            and isinstance(node.args[1].value, str)
        ):
            defaults["history_host"] = node.args[1].value
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            match = re.match(r"^cd ((?:~/|/)[\w./-]+) && git log ", node.value)
            if match:
                defaults["history_repo"] = match[1]
    return defaults


def prepare(checkout, destination):
    checkout = Path(checkout).expanduser().resolve(strict=True)
    data = checkout / "local"
    dest = Path(destination).expanduser().resolve()
    if dest.exists() or dest.is_relative_to(checkout):
        raise ValueError("Select a new destination outside the original checkout.")
    original, counts = audit(data)
    profiles = parse((data / "printers.json").read_bytes())
    defaults = history_defaults(checkout / "fleet" / "files.py")
    additions = 0
    for row in profiles.values():
        if not row.get("history"):
            continue
        for k, v in defaults.items():
            if k not in row:
                row[k] = v
                additions += 1
        if row.get("history_host") and row["history_host"] not in profiles:
            raise ValueError("Unresolved history host.")
        if "history_repo" not in row:
            raise ValueError("Identify the existing archive location before migration.")
    dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        copy = Path(tmp) / "candidate"
        stage(data, copy)
        path = copy / "printers.json"
        if additions:
            backup = copy / "printers.before-migration.json"
            if backup.exists():
                raise ValueError("Original profile snapshot already exists.")
            path.rename(backup)
            with path.open("x", encoding="utf8") as f:
                json.dump(profiles, f, indent=2, ensure_ascii=False, allow_nan=False)
            path.chmod(0o600)
        with (copy / MARKER).open("x", encoding="ascii") as f:
            f.write("1\n")
        hashes, _ = audit(copy)
        for name, digest in original.items():
            saved = (
                Path("printers.before-migration.json")
                if additions and name == Path("printers.json")
                else name
            )
            if hashes.get(saved) != digest:
                raise ValueError("The staged copy differs from its source.")
        if (
            manifest(data) != original
            or parse(path.read_bytes()) != profiles
            or dest.exists()
            or dest.is_symlink()
        ):
            raise ValueError("The source or destination changed during preparation.")
        copy.rename(dest)
    return dict(counts, history_fields_added=additions, source_unchanged=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.checkout, args.destination)))
    except (OSError, ValueError, SyntaxError, TypeError, AttributeError):
        parser.error(
            "Migration stopped. Check source integrity, history routes, and the new destination. The working installation was not switched."
        )


if __name__ == "__main__":
    main()
