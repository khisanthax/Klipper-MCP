"""Install, repeat, exercise and uninstall a candidate in a disposable folder."""

import asyncio
import os
import subprocess
import tempfile
from pathlib import Path

from mcp import StdioServerParameters

from scripts.demo import run


def install(dest):
    (setup,) = Path("dist").resolve().glob("Klipper-MCP-*-Windows-x64.exe")
    subprocess.run(
        [
            setup,
            "/CURRENTUSER",
            "/VERYSILENT",
            "/SUPPRESSMSGBOXES",
            "/NOICONS",
            "/NORESTART",
            "/QUALIFY=1",
            "/DIR=" + str(dest),
        ],
        check=True,
        timeout=180,
    )
    assert (dest / "server.py").is_file()


def check():
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        dest = home / "Isolated installation"
        install(dest)
        profile = home / "data" / "printers.json"
        profile.parent.mkdir()
        profile.write_bytes(b'{"fixture":{"url":"http://demo.invalid"}}')
        install(dest)
        env = {
            "USERPROFILE": tmp,
            "HOME": tmp,
            "APPDATA": tmp,
            "LOCALAPPDATA": tmp,
            "PATH": os.environ["SYSTEMROOT"] + r"\System32",
            "SYSTEMROOT": os.environ["SYSTEMROOT"],
        }
        tool = dest / "python.exe"
        subprocess.run(
            [
                tool,
                "-B",
                "-c",
                "import tkinter as t; root=t.Tk();root.withdraw();from installer.gui import Manager;from installer.clients import runtime;Manager(root,[],runtime());root.update_idletasks();root.destroy()",
            ],
            cwd=home,
            env=env,
            check=True,
        )
        for op in ["register", "update", "remove"]:
            subprocess.run(
                [
                    tool,
                    "-B",
                    "-m",
                    "installer",
                    op,
                    "--clients",
                    "cursor",
                    "--profiles",
                    profile,
                    "--config",
                    home / "client.json",
                ],
                cwd=home,
                env=env,
                check=True,
            )

        def launch(profiles):
            return StdioServerParameters(
                command=str(tool),
                args=["-B", str(dest / "server.py")],
                env={**env, "KLIPPER_PROFILES": str(profiles)},
                cwd=tmp,
            )

        result = asyncio.run(run(launch))
        assert (
            len(result["tools"]) == 18
            and result["printers"]["enclosed"]["job"] == "printing"
            and result["printers"]["bench"]["job"] == "standby"
        )
        (uninstaller,) = dest.glob("unins*.exe")
        subprocess.run(
            [uninstaller, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], check=True, timeout=90
        )
        assert not tool.exists() and profile.read_bytes() == b'{"fixture":{"url":"http://demo.invalid"}}'
        print(
            "Windows install, repeat, Tk, client lifecycle, 18 tools, 2 status results and uninstall passed."
        )


if __name__ == "__main__":
    check()
