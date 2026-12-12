"""Launch the built wheel outside the source tree via uvx. No personal profiles."""

import asyncio
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from mcp import StdioServerParameters

from scripts.demo import run


def check():
    (wheel,) = Path("dist").resolve().glob("klipper_fleet_mcp-*.whl")
    with ZipFile(wheel) as z:
        assert {
            "fleet/catalogs/klipper.json",
            "fleet/catalogs/moonraker.json",
            "server.py",
            "installer/editor.py",
        } <= set(z.namelist())
        assert not any(
            "/local/" in x or "printers.json" in x or "direct_url.json" in x for x in z.namelist()
        )
    with tempfile.TemporaryDirectory() as temp:
        cmd = [shutil.which("uvx"), "--isolated", "--from", str(wheel)]
        subprocess.run(
            [
                *cmd,
                "klipper-mcp-setup",
                "list",
                "--clients",
                "cursor",
                "--config",
                str(Path(temp) / "absent.json"),
            ],
            cwd=temp,
            check=True,
            stdout=subprocess.PIPE,
        )

        def launch(profile):
            return StdioServerParameters(
                command=cmd[0],
                args=[*cmd[1:], "klipper-fleet-mcp", "--profiles", str(profile)],
                cwd=temp,
                env={
                    k: v
                    for k, v in os.environ.items()
                    if k in ("SYSTEMROOT", "LOCALAPPDATA", "APPDATA", "UV_CACHE_DIR", "UV_SYSTEM_CERTS")
                },
            )

        result = asyncio.run(run(launch))
        assert len(result["tools"]) == 18
        assert {k: v["job"] for k, v in result["printers"].items()} == {
            "bench": "standby",
            "enclosed": "printing",
        }
        print("Isolated wheel, manager and uvx status passed for both fixtures.")


if __name__ == "__main__":
    check()
