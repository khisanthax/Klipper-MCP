"""Stage and verify a copy. No client registration, service switch or network access."""

import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

from .profiles import parse


def manifest(root):
    output = {}
    for folder, dirs, files in os.walk(root, onerror=_fail):
        for name in dirs + files:
            member = Path(folder) / name
            if (
                member.is_symlink()
                or getattr(member, "is_junction", lambda: False)()
                or getattr(member.lstat(), "st_file_attributes", 0) & 1024
            ):
                raise ValueError("Resolve links or reparse points before migration.")
            if name in files:
                if not member.is_file():
                    raise ValueError("Unexpected file type.")
                with member.open("rb") as stream:
                    output[member.relative_to(root)] = hashlib.file_digest(stream, "sha256").hexdigest()
    return output


def _fail(error):
    raise error


def audit(root):
    hashes = manifest(root)
    profiles = parse((root / "printers.json").read_bytes())
    if not profiles:
        raise ValueError("No profiles to migrate.")
    verified = 0
    for idx in (root / "backups").glob("*/*/index.json"):
        for key in json.loads(idx.read_text(encoding="utf8")).values():
            if (
                not re.fullmatch("[0-9a-f]{64}", key)
                or hashes.get(idx.parent.relative_to(root) / key) != key
            ):
                raise ValueError("Invalid backup index or blob.")
            verified += 1
    return hashes, {"profiles": len(profiles), "files": len(hashes), "indexed_blobs": verified}


def stage(source, destination):
    source = source.expanduser().resolve(strict=True)
    dest = destination.expanduser().absolute()
    if dest.exists() or dest.is_symlink() or dest.resolve().is_relative_to(source):
        raise ValueError("Choose a new destination outside the source.")
    original, counts = audit(source)
    dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        copy = Path(tmp) / "stage"
        copy.mkdir(mode=0o700)
        shutil.copytree(source, copy, dirs_exist_ok=True, symlinks=True)
        copy.chmod(0o700)
        if audit(copy)[0] != original or manifest(source) != original:
            raise ValueError("Source changed during staging or copy differed.")
        if dest.exists():
            raise ValueError("Destination appeared during staging.")
        copy.rename(dest)
    if audit(dest)[0] != original:
        raise ValueError("Final comparison failed. Do not switch clients.")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(stage(args.source, args.destination)))
    except (OSError, ValueError, TypeError, AttributeError):
        parser.error(
            "Cannot verify profiles or backups. Check both paths, permissions, hashes and available space. The original was not replaced."
        )


if __name__ == "__main__":
    main()
