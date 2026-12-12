"""Install, repeat, exercise and uninstall a candidate in a disposable folder."""

import asyncio
import os
import subprocess
import tempfile
from pathlib import Path

from mcp import StdioServerParameters

from scripts.demo import run


def install(dest, setup=None):
    if setup is None:
        (setup,) = Path("dist").resolve().glob("Klipper-MCP-*-Windows-x64.exe")
    subprocess.run(
        [
            setup,
            "/CURRENTUSER",
            "/VERYSILENT",
            "/SUPPRESSMSGBOXES",
            "/NOICONS",
            "/NOCLOSEAPPLICATIONS",
            "/NORESTARTAPPLICATIONS",
            "/NORESTART",
            "/QUALIFY=1",
            "/DIR=" + str(dest),
        ],
        check=True,
        timeout=180,
    )
    assert (dest / "server.py").is_file()


GUI_CHECK = """
import tkinter as tk
from pathlib import Path
from installer.clients import runtime,discover
from installer.gui import Manager
root=tk.Tk()
root.withdraw()
try:
    run=runtime()
    assert run.python.name=="python.exe"
    assert run.profiles==Path.home()/".klipper-mcp"/"printers.json"
    screen=Manager(root,discover(),run)
    root.update_idletasks()
    assert len(screen.tabs.tabs())==2
    assert not any(flag.get() for flag in screen.selected.values())
    editor=screen.editor
    if not run.profiles.exists():
        assert "Save printer" in screen.note.get()
        editor.fields["name"].set("fixture")
        editor.fields["url"].set("http://demo.invalid")
        editor.buttons["Save printer"].invoke()
    assert editor.db.rows=={"fixture":{"url":"http://demo.invalid"}}
    assert "Register" in screen.note.get()
    from installer.clients import configure, custom
    client=custom(Path.home()/"test-client.json")
    assert not configure([client],run,"register")[1]
    before=client.path.read_bytes()
    bad=Path.home()/"bad.json"
    bad.write_text("[]")
    assert configure([client],runtime(bad),"update")[1]
    assert client.path.read_bytes()==before
    assert not configure([client],run,"remove")[1]
    Path("gui-passed").touch()
finally:
    root.destroy()
"""


def check():
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        dest = home / "Isolated installation"
        profile = home / ".klipper-mcp" / "printers.json"
        env = {
            "USERPROFILE": tmp,
            "HOME": tmp,
            "APPDATA": tmp,
            "LOCALAPPDATA": tmp,
            "PATH": os.environ["SYSTEMROOT"] + r"\System32",
            "SYSTEMROOT": os.environ["SYSTEMROOT"],
        }
        tool = dest / "python.exe"
        for _ in range(2):
            install(dest)
            subprocess.run(
                [dest / "pythonw.exe", "-B", "-c", GUI_CHECK], cwd=home, env=env, check=True, timeout=45
            )
            (home / "gui-passed").unlink()
        saved = profile.read_bytes()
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
        assert not tool.exists() and profile.read_bytes() == saved
        print(
            "Windows install, repeat, Tk, client lifecycle, 18 tools, 2 status results and uninstall passed."
        )


if __name__ == "__main__":
    check()
