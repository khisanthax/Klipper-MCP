"""Rehearse RC4 to the current Windows build and back in one disposable installation."""

import argparse
import asyncio
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

from mcp import StdioServerParameters

from scripts.demo import run
from scripts.windows import VERSION
from scripts.windows_check import install

RC4_SHA256 = "04adae71cf6cdda95d2fbae5988f6c65bf6746881964751bc7fadb8d7e7da838"


def uninstall(dest):
    (uninstaller,) = dest.glob("unins*.exe")
    subprocess.run([uninstaller, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], check=True, timeout=90)
    assert not (dest / "python.exe").exists()


def check(previous):
    if hashlib.sha256(previous.read_bytes()).hexdigest() != RC4_SHA256:
        raise ValueError("Expected the published RC4 Windows setup")
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        dest = home / "Isolated installation"
        tool = dest / "python.exe"
        data = home / ".klipper-mcp"
        data.mkdir()
        profiles = data / "printers.json"
        profiles.write_text(json.dumps({"fixture": {"url": "http://demo.invalid"}}))
        backup = data / "backups" / "fixture" / "sample"
        backup.mkdir(parents=True)
        (backup / "index.json").write_text("{}")
        settings = home / "client.json"
        settings.write_text('{"theme":"light"}')
        env = dict.fromkeys(("USERPROFILE", "HOME", "APPDATA", "LOCALAPPDATA"), tmp)
        env.update(SYSTEMROOT=os.environ["SYSTEMROOT"], PATH=os.environ["SYSTEMROOT"] + r"\System32")

        def execute(*args):
            return subprocess.check_output([tool, "-B", *args], env=env, cwd=tmp, timeout=45)

        def verify(expected):
            versions = (
                execute(
                    "-c",
                    "import importlib.metadata as m; print(','.join(d.version for d in "
                    "m.distributions(name='klipper-fleet-mcp')))",
                )
                .decode()
                .strip()
            )
            assert versions == expected, versions
            assert {p: p.read_bytes() for p in saved} == saved
            entry = json.loads(settings.read_bytes())["mcpServers"]["klipper_fleet"]
            assert Path(entry["command"]) == tool and Path(entry["args"][-1]) == dest / "server.py"

            def launch(path):
                return StdioServerParameters(
                    command=entry["command"],
                    args=entry["args"],
                    cwd=tmp,
                    env={**env, "KLIPPER_DATA": str(data), "KLIPPER_PROFILES": str(path)},
                )

            result = asyncio.run(run(launch))
            assert len(result["tools"]) == 18
            assert {k: v["job"] for k, v in result["printers"].items()} == {
                "bench": "standby",
                "enclosed": "printing",
            }
            print(
                expected,
                "single version, settings, data, 18 tools and two fixture reads passed",
                flush=True,
            )

        install(dest, previous)
        execute(
            "-m",
            "installer",
            "register",
            "--clients",
            "cursor",
            "--profiles",
            profiles,
            "--config",
            settings,
        )
        assert json.loads(settings.read_bytes())["theme"] == "light"
        saved = {p: p.read_bytes() for p in (profiles, backup / "index.json", settings)}
        verify("1.0.0rc4")
        install(dest)
        verify(VERSION)
        uninstall(dest)
        install(dest, previous)
        verify("1.0.0rc4")
        uninstall(dest)
        assert all(p.read_bytes() == content for p, content in saved.items())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="Verified RC4 Windows setup")
    check(parser.parse_args().previous.resolve())
