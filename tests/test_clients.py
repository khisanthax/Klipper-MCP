"""Isolated integration checks. No user settings or real printer profiles."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from installer.clients import configure, custom, discover, runtime
from installer.settings import NAME, Conflict, apply, decode, render


@pytest.fixture
def targets(tmp_path):
    clients = discover(tmp_path, "linux", {}, lambda _: None)
    return {c.key: c for c in [*clients, custom(tmp_path / "third party.json")]}


@pytest.fixture
def run(tmp_path):
    path = tmp_path / "profiles with spaces.json"
    path.write_text("{}")
    return runtime(path)


def contents(c):
    return decode(c.path.read_text(encoding="utf-8-sig"), c.kind)


@pytest.mark.parametrize(
    "key",
    [
        "codex",
        "claude-desktop",
        "claude-code",
        "gemini",
        "copilot",
        "vscode",
        "cursor",
        "windsurf",
        "other",
    ],
)
def test_lifecycle(targets, run, tmp_path, key):
    c = targets[key]
    assert c.status(run) == "No registration"
    orig = (
        '# keep\r\nmode = "quiet"\r\n[mcp_servers.neighbor]\r\ncommand = "keep"\r\n'
        if key == "codex"
        else json.dumps({"mode": "quiet", c.table: {"neighbor": {"command": "keep"}}})
    )
    c.path.parent.mkdir(parents=True, exist_ok=True)
    c.path.write_bytes(orig.encode("utf-8-sig"))
    backups = tmp_path / "backups"
    assert apply(c, run, "register", backups) == "registered"
    assert c.status(run) == "Registered"
    assert next(backups.iterdir()).read_bytes() == orig.encode("utf-8-sig")
    entry = contents(c)[c.table][NAME]
    assert entry == {
        "command": str(run.python),
        "args": ["-B", str(run.script)],
        "env": {"KLIPPER_PROFILES": str(run.profiles)},
        **c.defaults,
    }
    assert apply(c, run, "register", backups) == "unchanged"
    assert apply(c, run, "update", backups) == "unchanged"
    assert len(list(backups.iterdir())) == 1
    moved = replace(run, profiles=tmp_path / "other path.json")
    with pytest.raises(Conflict):
        apply(c, moved, "register", backups)
    assert c.status(moved) == "Other profiles"
    assert apply(c, moved, "update", backups) == "updated"
    assert c.status(moved) == "Registered"
    assert apply(c, moved, "remove", backups) == "removed"
    assert apply(c, moved, "remove", backups) == "unchanged"
    assert c.path.read_bytes().startswith(b"\xef\xbb\xbf")
    assert contents(c) == decode(orig, c.kind)
    if key == "codex":
        assert "# keep" in c.path.read_text(encoding="utf8")
    assert all(not t.path.exists() for t in targets.values() if t != c)


def test_jsonc_literals_and_comments(targets, run):
    c = targets["vscode"]
    text = '{\r\n // preference\r\n "text":"//literal,}/* */",\r\n "servers":{ /* neighbor */ "z":{"tools":[1,2,]},},\r\n}'
    add = render(text, c, run, "register")
    edited = add.replace('"command":', '"disabled": true, "command":').replace(
        '"KLIPPER_PROFILES":', '"EXTRA": "keep", "KLIPPER_PROFILES":'
    )
    out = render(edited, c, replace(run, profiles=Path("new")), "update")
    assert decode(out, "json")["servers"][NAME]["env"]["EXTRA"] == "keep"
    assert decode(out, "json")["servers"][NAME]["disabled"] is True
    end = render(out, c, run, "remove")
    for string in ("// preference", "/* neighbor */", "//literal,}/* */", "\r\n"):
        assert string in end
    assert decode(end, "json") == decode(text, "json")


def test_codex_custom_timeouts_and_env(targets, run):
    c = targets["codex"]
    text = render("", c, run, "register").replace("1800", "900 # custom") + '\nEXTRA = "retain"\n'
    result = render(text, c, replace(run, profiles=Path("new.json")), "update")
    assert "900 # custom" in result
    assert decode(result, "toml")[c.table][NAME]["env"]["EXTRA"] == "retain"


@pytest.mark.parametrize(
    "text",
    [
        "[",
        "[]",
        '{"a":0,"a":1}',
        '{"mcpServers":1}',
        '{"mcpServers":{"klipper_fleet":{"command":"unrelated"}}}',
        '{"mcpServers":{"klipper_fleet":null}}',
    ],
)
def test_failure_is_local(text, targets, run, tmp_path):
    bad = targets["other"]
    bad.path.write_text(text)
    for op in ("register", "update", "remove"):
        results, errors = configure([bad, targets["cursor"]], run, op, tmp_path / "bak")
        assert set(results) == {"cursor"} and set(errors) == {"other"}
        assert bad.path.read_text() == text
        assert "unrelated" not in str(errors)


def test_external_edit(targets, run, tmp_path, monkeypatch):
    c = targets["other"]
    c.path.write_bytes(b"{}")
    real = Path.read_bytes
    count = 0

    def changing(self):
        nonlocal count
        if self == c.path:
            count += 1
            if count == 2:
                self.write_bytes(b'{"new":1}')
        return real(self)

    monkeypatch.setattr(Path, "read_bytes", changing)
    with pytest.raises(Conflict, match="changed"):
        apply(c, run, "register", tmp_path / "bak")
    assert contents(c) == {"new": 1}


def test_paths(tmp_path):
    env = {"CODEX_HOME": str(tmp_path / "custom"), "COPILOT_HOME": str(tmp_path / "cp")}
    mac = {c.key: c for c in discover(tmp_path, "darwin", env, lambda k: k == "claude")}
    assert mac["codex"].path == tmp_path / "custom/config.toml"
    assert mac["claude-code"].detected
    assert (
        mac["claude-desktop"].path
        == tmp_path / "Library/Application Support/Claude/claude_desktop_config.json"
    )
    assert mac["copilot"].path == tmp_path / "cp/mcp-config.json"
    win = {c.key: c for c in discover(tmp_path, "win32", {}, lambda _: None)}
    assert win["vscode"].path == tmp_path / "AppData/Roaming/Code/User/mcp.json"
    assert win["windsurf"].path == tmp_path / ".codeium/windsurf/mcp_config.json"
    assert win["cursor"].path == tmp_path / ".cursor/mcp.json"
    assert win["gemini"].path == tmp_path / ".gemini/settings.json"


def test_gui(targets, run, tmp_path, monkeypatch):
    tk = pytest.importorskip("tkinter")
    from installer import gui

    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("No Tk display")
    root.withdraw()
    try:
        monkeypatch.setattr(Path, "home", lambda: tmp_path)
        monkeypatch.setattr(gui.messagebox, "askokcancel", lambda *_: True)
        monkeypatch.setattr(gui.messagebox, "showinfo", lambda *_: None)
        monkeypatch.setattr(gui.messagebox, "showwarning", lambda *_: pytest.fail("GUI settings failure"))
        screen = gui.Manager(root, list(targets.values()), run)
        assert not any(x.get() for x in screen.selected.values())
        for op in ("register", "update", "remove"):
            screen.selected["cursor"].set(True)
            screen.buttons[op].invoke()
            assert not screen.selected["cursor"].get()
            assert not targets["codex"].path.exists()
            assert (NAME in contents(targets["cursor"])["mcpServers"]) == (op != "remove")
    finally:
        root.destroy()


@pytest.mark.parametrize(
    "key",
    [
        "codex",
        "claude-desktop",
        "claude-code",
        "gemini",
        "copilot",
        "vscode",
        "cursor",
        "windsurf",
        "other",
    ],
)
async def test_generated_stdio_recipe(key, targets, tmp_path):
    from mcp import StdioServerParameters

    from scripts.demo import run

    def launch(path):
        c = targets[key]
        apply(c, runtime(path), "register", tmp_path / "backup")
        entry = contents(c)[c.table][NAME]
        return StdioServerParameters(**{k: entry[k] for k in ("command", "args", "env")})

    result = await run(launch)
    assert len(result["tools"]) == 18
    assert result["printers"]["bench"]["job"] == "standby"
    assert result["printers"]["enclosed"]["linear_eta_seconds"] == 900
