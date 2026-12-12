"""Prepare one virtual environment and open the client manager."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", type=Path, default=ROOT / ".venv")
    parser.add_argument("--skip-register", action="store_true", help="Install dependencies only")
    args, forward = parser.parse_known_args()
    env = args.environment.absolute()
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        subprocess.run([sys.executable, "-m", "venv", str(env)], check=True)
    lock = ROOT / "requirements.lock"
    stamp = env / ".klipper-requirements"
    if not stamp.exists() or stamp.read_bytes() != lock.read_bytes() or args.skip_register:
        subprocess.run(
            [python, "-m", "pip", "install", "--disable-pip-version-check", "-r", lock], check=True
        )
        subprocess.run([python, "-m", "pip", "check"], check=True)
        stamp.write_bytes(lock.read_bytes())
    if args.skip_register:
        return 0
    profiles = ROOT / "local" / "printers.json"
    if (
        not os.getenv("KLIPPER_PROFILES")
        and not profiles.exists()
        and "--profiles" not in forward
        and (not forward or forward[0] in ("register", "gui"))
    ):
        profiles.parent.mkdir(mode=0o700, exist_ok=True)
        with profiles.open("xb") as f:
            f.write((ROOT / "printers.example.json").read_bytes())
        print("Edit local/printers.json to replace the reserved example addresses.")
    return subprocess.call([python, ROOT / "install.py", "--manager", *forward])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--manager"]:
        del sys.argv[1]
        from installer.__main__ import main as manager

        raise SystemExit(manager())
    raise SystemExit(main())
