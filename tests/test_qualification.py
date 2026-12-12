import json
import os
import tomllib

import pytest
from test_fleet import sim as sim

import server
from fleet import files
from fleet.transport import Printer
from scripts.timeouts import apply


def test_timeouts_only_change_own_table(tmp_path):
    cfg = tmp_path / "config.toml"
    cfg.write_bytes(
        b"[mcp_servers.demo]\r\nabc=42\r\n[mcp_servers.klipper_fleet]\r\ntool_timeout_sec=500\r\n"
    )
    apply(cfg)
    previous = cfg.read_bytes()
    apply(cfg)
    assert previous == cfg.read_bytes()
    data = tomllib.loads(previous.decode())["mcp_servers"]
    assert data["demo"] == {"abc": 42}
    assert data["klipper_fleet"] == {"tool_timeout_sec": 500, "startup_timeout_sec": 30}


@pytest.mark.skipif(os.name != "nt", reason="Windows OpenSSH")
async def test_ssh_minimal_env(monkeypatch):
    monkeypatch.delenv("PROGRAMDATA", raising=False)
    seen = []

    class Process:
        returncode = 0

        async def communicate(self):
            return b"ok", b""

    async def launch(*args, **kwargs):
        seen.append((args, kwargs["env"].get("PROGRAMDATA")))
        return Process()

    monkeypatch.setattr("asyncio.create_subprocess_exec", launch)
    p = Printer("fake", {"url": "http://fake", "ssh": "second", "via": "first"})
    await p.ssh("hostname")
    assert seen[0][1] and seen[0][0][-2] == "first"
    assert "second hostname" in seen[0][0][-1]
    await p.http.aclose()


async def test_schema():
    tools = await server.mcp.list_tools()
    assert len(tools) == 18
    assert all(t.outputSchema for t in tools if t.name != "snapshot")


async def test_partial_restore(sim):
    s, p = sim
    snap = await files.backup(p, paths=["printer.cfg", "missing.cfg"])
    assert snap["count"] == 1 and not snap["complete"]
    r = await files.restore(p, snap["backup_id"])
    assert not r["complete"] and "missing.cfg" in r["missing_from_capture"]


async def test_checksum_and_create(sim):
    s, p = sim
    result = await files.save_config(p, "new.cfg", b"hello", "missing")
    assert result["verified"]
    assert any(files.digest(b"hello").encode() in data for _, _, data in s.calls)


async def test_moonraker_calls(sim):
    s, p = sim
    routes = [
        ("/machine/update/client", "POST", {"name": "test"}),
        ("/server/database/item", "DELETE", None),
        ("/server/job_queue/job", "POST", {"filenames": ["example.gcode"]}),
        ("/machine/device_power/device", "POST", {"device": "demo", "action": "off"}),
        ("/server/webcams/item", "POST", {"name": "sample"}),
        ("/server/history/job", "DELETE", None),
    ]
    for route, verb, body in routes:
        assert (await server.moonraker("test", route, verb, body=body))["result"] == "ok"
        method, path, payload = s.calls[-1]
        assert (method, path) == (verb, route)
        if body:
            assert json.loads(payload) == body


async def test_menu_and_general_reads(sim):
    s, p = sim
    for kind, search in (
        ("api", "server.spoolman.proxy"),
        ("upstream", "G1"),
        ("fields", "gcode"),
        ("sections", "macro"),
    ):
        assert (await server.discover("test", kind, search))["total"]
    result = await server.query_objects("test", {"print_stats": ["state"]})
    assert result["status"]["print_stats"]["state"] == "printing"


async def test_unsupported_command_still_dispatches(sim):
    s, p = sim
    assert not (await server.inspect_command("test", "NEW_TOOL_CHANGE"))["advertised"]
    result = await server.gcode("test", "NEW_TOOL_CHANGE", {"tool": 0}, transport="http")
    assert result["script_acknowledged"]
    assert json.loads(s.calls[-1][-1])["script"] == "NEW_TOOL_CHANGE TOOL=0"


async def test_broken_klippy_still_allows_disk_inspection(sim):
    s, p = sim
    from fleet.transport import Failure

    original = p.request

    async def broken(path, *args, **kw):
        if path.startswith("/printer/"):
            raise Failure("offline")
        return await original(path, *args, **kw)

    p.request = broken
    tree = await server.configuration("test")
    assert tree["entry_assumed_because"] and "error" in tree["loaded_warnings"] and len(tree["files"]) == 2
    snap = await files.backup(p)
    assert not snap["complete"] and snap["count"] == 2


async def test_active_files_read_once(sim):
    s, p = sim
    await files.backup(p)
    assert sum(path.startswith("/server/files/config/") for _, path, _ in s.calls) == 2


async def test_journal_profile(sim):
    s, p = sim
    calls = []

    async def ssh(cmd):
        calls.append(cmd)
        return {"exit_code": 1, "stderr": "not permitted", "stdout": ""}

    p.ssh = ssh
    assert "error" in await server.logs("test", "journal")
    p.profile["journal_sudo"] = True
    await server.logs("test", "journal")
    assert calls[0].startswith("journalctl ") and calls[1].startswith("sudo -n journalctl ")
