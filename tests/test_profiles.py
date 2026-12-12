import json
from pathlib import Path

import httpx
import pytest

from installer.profiles import ProfileError, Profiles, probe, validate

DEMO = {"url": "http://demo.invalid:7125"}


def test_profile_preservation_and_conflict(tmp_path):
    path = tmp_path / "profiles.json"
    a = Profiles(path, tmp_path / "backup")
    b = Profiles(path, tmp_path / "backup")
    row = {**DEMO, "cameras": [{"name": "test"}], "ssh": "host", "via": "jump", "api_key_env": "TEST_KEY"}
    a.change(None, "bench", row)
    with pytest.raises(ProfileError, match="Reload"):
        b.change(None, "second", DEMO)
    a.change(None, "other", {**DEMO, "history_host": "bench"})
    original = path.read_bytes()
    a.change("bench", "renamed", row)
    loaded = Profiles(path).rows
    assert loaded["other"]["history_host"] == "renamed" and loaded["renamed"] == row
    assert original in [p.read_bytes() for p in a.backups.iterdir()]
    with pytest.raises(ProfileError, match="history"):
        a.change("renamed")
    a.change("other")
    a.change("renamed")
    assert json.loads(path.read_text()) == {}


@pytest.mark.parametrize(
    "change",
    [
        {"url": "bad"},
        {"url": "http://example.invalid:bad"},
        {"url": "https://example.invalid/?k=x"},
        {"ssh": "-oOption"},
        {"ssh": "host name"},
        {"via": "jump"},
        {"bearer_env": "not a name"},
    ],
)
def test_reject_invalid(change):
    with pytest.raises(ProfileError):
        validate("demo", {**DEMO, **change})


async def test_probe(monkeypatch):
    monkeypatch.setenv("SIM_KEY", "example")

    def handle(r):
        assert r.headers.get("x-api-key") == "example"
        if r.method == "POST":
            assert r.url.path == "/printer/objects/query"
            result = {
                "status": {
                    "gcode": {"commands": ["G0"]},
                    "configfile": {"config": {"gcode_macro A": {"gcode": "G0"}}},
                }
            }
        else:
            result = {
                "/server/info": {"klippy_state": "ready"},
                "/printer/gcode/help": {},
                "/printer/objects/list": {"objects": ["mmu"]},
            }[r.url.path]
        return httpx.Response(200, json={"result": result})

    out = await probe("demo", {**DEMO, "api_key_env": "SIM_KEY"}, httpx.MockTransport(handle))
    assert all(x in out for x in ["Happy Hare", "2 commands", "1 macros", "ready", "help"])
    assert "example" not in out
    monkeypatch.delenv("SIM_KEY")
    with pytest.raises(ProfileError, match="variable"):
        await probe("demo", {**DEMO, "api_key_env": "SIM_KEY"}, httpx.MockTransport(handle))


def test_editor_controls(tmp_path, monkeypatch):
    tk = pytest.importorskip("tkinter")
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("Tk display required")
    from installer import editor
    from installer.clients import runtime
    from installer.gui import Manager

    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(editor.messagebox, "askyesno", lambda *_: True)
    path = tmp_path / "printers.json"
    root.withdraw()
    try:
        ui = Manager(root, [], runtime(path)).editor
        ui.fields["name"].set("test")
        ui.fields["url"].set(DEMO["url"])
        ui.buttons["Save printer"].invoke()
        assert Profiles(path).rows == {"test": DEMO}
        ui.fields["ssh"].set("example")
        ui.save()
        assert Profiles(path).rows["test"]["ssh"] == "example"
        ui.remove()
        assert not Profiles(path).rows
    finally:
        root.destroy()
