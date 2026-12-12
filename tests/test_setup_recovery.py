"""First-time user errors should be specific, local, reversible and credential free."""

import json
from pathlib import Path

import httpx
import pytest

from installer.clients import configure, custom, runtime
from installer.profiles import ProfileError, probe


@pytest.mark.parametrize(
    "code,hint",
    [
        (401, "authentication"),
        (403, "permission"),
        (404, "port"),
        (302, "redirect"),
        (502, "proxy"),
        (200, "Moonraker"),
    ],
)
async def test_probe_errors(code, hint):
    def handle(req):
        return httpx.Response(code, content=b"<html>private upstream response</html>")

    with pytest.raises(ProfileError) as error:
        await probe("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    assert hint.lower() in str(error.value).lower()
    assert "private" not in str(error.value) and "fixture" not in str(error.value)


@pytest.mark.parametrize("exc,hint", [(httpx.ConnectError, "address"), (httpx.ReadTimeout, "timed out")])
async def test_probe_transport(exc, hint):
    def handle(req):
        raise exc("private address")

    with pytest.raises(ProfileError, match=hint) as error:
        await probe("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    assert "private" not in str(error.value)


@pytest.mark.parametrize(
    "broken",
    [
        "{",
        "[]",
        '{"unrelated":{"description":"private"}}',
        '{"one":{"url":"http://fixture.invalid"},"one":{}}',
    ],
)
def test_invalid_shared_file_cannot_break_client(tmp_path, broken):
    target = custom(tmp_path / "client.json")
    profiles = tmp_path / "profiles.json"
    profiles.write_text(json.dumps({"one": {"url": "http://fixture.invalid"}}))
    original = runtime(profiles)
    backups = tmp_path / "backups"
    assert not configure([target], original, "register", backups)[1]
    before = target.path.read_bytes()
    bad = tmp_path / "bad.json"
    bad.write_text(broken)
    alternate = runtime(bad)
    result, errors = configure([target], alternate, "update", backups)
    assert not result and "profile" in errors["other"].lower() and "private" not in errors["other"]
    assert target.path.read_bytes() == before
    assert not configure([target], alternate, "remove", backups)[1]


def test_early_registration_has_actionable_message(tmp_path, tk_window, monkeypatch):
    from installer import gui

    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    path = tmp_path / "profiles.json"
    target = custom(tmp_path / "client.json")
    screen = gui.Manager(tk_window, [target], runtime(path))
    messages = []
    monkeypatch.setattr(gui.messagebox, "showinfo", lambda title, body: messages.append(body))
    monkeypatch.setattr(gui.messagebox, "askokcancel", lambda title, body: False)
    screen.selected["other"].set(True)
    try:
        screen.perform("register")
        assert messages and "Save printer" in messages[0]
        assert not target.path.exists()
    finally:
        tk_window.destroy()
