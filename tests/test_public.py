import json
import shlex

from test_fleet import sim as sim

from fleet import files
from fleet.transport import ROOT
from scripts import client_env, demo


async def test_demo_has_no_dependency_on_user_profiles(tmp_path, monkeypatch):
    monkeypatch.setenv("KLIPPER_PROFILES", str(tmp_path / "missing.json"))
    run = await demo.run()
    assert len(run["tools"]) == 18
    assert run["printers"]["bench"]["job"] == "standby"
    assert run["printers"]["enclosed"]["linear_eta_seconds"] == 900


async def test_history_profile_and_path(sim, monkeypatch):
    _, p = sim
    assert (await files.history(p, "", 1)) == {"available": False}
    p.profile.update(history="sample", history_repo="/example/Test Repo")
    commands = []

    async def fake(cmd):
        commands.append(shlex.split(cmd))
        return {"exit_code": 0}

    monkeypatch.setattr(p, "ssh", fake)
    await files.history(p, "tools/load.cfg", 5)
    assert commands[0][2] == "/example/Test Repo"
    assert commands[0][-1] == "sample/tools/load.cfg"


def test_child_environment(tmp_path, monkeypatch):
    profiles = tmp_path / "custom.json"
    profiles.write_text(json.dumps({"sample": {"api_key_env": "DEMO_VAR"}}))
    monkeypatch.setattr(client_env, "PROFILES", profiles)
    monkeypatch.setenv("DEMO_VAR", "synthetic")
    monkeypatch.setenv("UNRELATED", "not needed")
    assert client_env.client_env() == {"KLIPPER_PROFILES": str(profiles.resolve()), "DEMO_VAR": "synthetic"}


def test_sanitized_example():
    from urllib.parse import urlsplit

    profiles = json.loads((ROOT / "printers.example.json").read_text())
    assert profiles and all(urlsplit(p["url"]).hostname.endswith(".invalid") for p in profiles.values())


def test_reference_records():
    commands = json.loads((ROOT / "docs/klipper.json").read_text())
    api = json.loads((ROOT / "docs/moonraker.json").read_text())
    assert all(
        not str(default).startswith("self.")
        for c in commands.values()
        for default in c.get("inferred_defaults", {}).values()
    )
    assert api["printer.objects.query"]["parameters"] == ["objects"]
    assert commands["G1"]["names"] == ["E", "F", "X", "Y", "Z"]


def test_review_catches_live_output_without_exposing_it():
    from scripts.review import inspect

    for path in (
        "local/profiles.json",
        "docs/qualification.json",
        "docs/matrix.csv",
        "docs/fleet.json",
        "backups/item",
        "printer.cfg",
    ):
        assert "private artifact" in list(inspect(path, b""))
    assert "LAN address" in list(inspect("sample.md", ".".join(map(str, (10, 1, 2, 3))).encode()))
    assert "binary file" in list(inspect("docs/images/clients.png", b"changed" + bytes(1)))
    assert not list(inspect("api.json", b"GET /access/users/list"))
    assert "credential assignment" in list(inspect("sample", b"secret=" + b"x" * 20))


def test_public_tool_inventory_is_current():
    import asyncio

    import server

    names = {t.name for t in asyncio.run(server.mcp.list_tools())}
    table = (
        (ROOT / "docs" / "OPERATIONS.md").read_text(encoding="utf8").split("## Connection properties")[0]
    )
    documented = {
        row.split("|")[1].strip()
        for row in table.splitlines()
        if row.startswith("| ") and row.split("|")[1].strip() not in ("Tool", "---")
    }
    assert documented == names
