"""Regression cases from the isolated Windows and long-lived client reviews."""

import json
from datetime import UTC, datetime

import pytest

import server
from fleet import diagnostics, transport
from installer.clients import configure, custom, runtime
from installer.settings import NAME


def test_staged_data_mismatch(tmp_path):
    profile = tmp_path / "printers.json"
    profile.write_text('{"bench":{"url":"http://fixture.invalid"}}')
    client = custom(tmp_path / "example.json")
    run = runtime(profile)
    configure([client], run, "register", tmp_path / "bak")
    (tmp_path / ".klipper-migrated").write_text("1\n")
    assert client.status(run) == "Other data folder"
    assert configure([client], run, "update", tmp_path / "bak")[0] == {"other": "updated"}
    assert client.status(run) == "Registered"
    assert json.loads(client.path.read_bytes())["mcpServers"][NAME]["env"]["KLIPPER_DATA"] == str(
        tmp_path.resolve()
    )


def test_first_printer_guidance(tmp_path, tk_window, monkeypatch):
    from installer import gui

    client = custom(tmp_path / "settings.json")
    path = tmp_path / "printers.json"
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    screen = gui.Manager(tk_window, [client], runtime(path))
    try:
        assert "Save printer" in screen.note.get()
        screen.editor.fields["name"].set("fixture")
        screen.editor.fields["url"].set("http://fixture.invalid")
        screen.editor.save()
        assert "Register" in screen.note.get()
        screen.profiles.set(str(tmp_path / "missing.json"))
        assert "Reload" in screen.note.get()
        monkeypatch.setattr(gui.filedialog, "askopenfilename", lambda **kwargs: str(path))
        screen.browse()
        assert "Register" in screen.note.get()
    finally:
        tk_window.destroy()


@pytest.mark.parametrize("credential", ["api_key_env", "bearer_env"])
async def test_missing_auth_is_local_to_profile(tmp_path, monkeypatch, credential):
    path = tmp_path / "printers.json"
    profiles = {
        "bench": {"url": "http://fixture.invalid"},
        "other": {"url": "http://other.invalid", credential: "UNSET_TEST_KEY"},
    }
    path.write_text(json.dumps(profiles))
    monkeypatch.delenv("UNSET_TEST_KEY", raising=False)
    fleet = transport.Fleet(path)
    monkeypatch.setattr(server, "fleet", fleet)
    seen = []

    async def status(p, detail):
        seen.append(p.name)
        return {"job": "standby"}

    async def backup(p, all_files):
        return {"saved": p.name}

    monkeypatch.setattr(server.disc, "status", status)
    monkeypatch.setattr(server.files, "backup", backup)
    try:
        result = (await server.fleet_status())["printers"]
        assert "credential" in result["other"]["error"].lower()
        assert "UNSET_TEST_KEY" not in str(result)
        assert seen == ["bench"]
        assert (await server.fleet_status("bench"))["printers"] == {"bench": {"job": "standby"}}
        with pytest.raises(transport.Failure, match="credential"):
            await fleet.get("other")
        assert (await server.backup_config())["other"] == result["other"]
        old = await fleet.get("bench")
        del profiles["other"][credential]
        path.write_text(json.dumps(profiles))
        assert (await fleet.get("other")).name == "other"
        assert await fleet.get("bench") is old
    finally:
        await fleet.close()


async def test_rejected_reloads_close_new_clients(tmp_path, monkeypatch):
    path = tmp_path / "printers.json"
    path.write_text('{"bench":{"url":"http://fixture.invalid"},"bad":{"url":"not-a-url"}}')
    fleet = transport.Fleet(path)
    original = transport.Printer
    made = []

    def track(*args):
        made.append(original(*args))
        return made[-1]

    monkeypatch.setattr(transport, "Printer", track)
    try:
        for _ in range(3):
            with pytest.raises(ValueError):
                await fleet.load()
        assert all(p.http.is_closed for p in made)
    finally:
        for p in made:
            await p.http.aclose()


def test_journal_offset():
    assert (
        diagnostics.event_time("2026-01-02T06:15:01-0500 mcu shutdown")
        == datetime(2026, 1, 2, 11, 15, 1, tzinfo=UTC).timestamp()
    )


async def test_recorder_non_object():
    class Recorder:
        profile = {"recorder": "synthetic"}

        async def ssh(self, *args):
            return {"exit_code": 0, "stdout": 'null\n[]\n{"kind":"event","message":"heater fault"}'}

    rows = await diagnostics.logs(Recorder(), "recorder")
    assert len(rows["items"]) == 1 and "heater fault" in rows["items"][0]["message"]
    assert any("2" in str(note) for note in rows["notes"])
