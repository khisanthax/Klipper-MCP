import json
import subprocess
import sys

import pytest
from test_fleet import sim as sim

import server
from fleet import commands, files
from fleet.locking import Busy
from fleet.transport import Failure, Printer


@pytest.mark.parametrize("registry", [None, {}, [], {"unnamed": None}, ["unnamed"], {"unnamed": "legacy"}])
async def test_variant(sim, registry):
    s, p = sim
    s.objects["gcode"]["commands"] = registry
    s.objects["configfile"]["config"]["gcode_macro Hidden"] = {
        "gcode": 'A\n{params.ACTION} X={params.get("F", 7)} Y={params[idx]}\n;B'
    }
    row = await server.inspect_command("test", "hidden")
    assert row["reported_by"] == ["config"]
    assert row["parameters"]["F"]["default_expression"] == "7"
    assert row["dynamic_references"] and row["calls"] == ["A"]
    assert "get" not in row["parameters"]
    data = await server.discover("test", "commands")
    assert "B" in data["items"] and data["coverage"]["outside_registry"] >= 2
    if registry:
        assert (await server.inspect_command("test", "unnamed"))["parameters"] == "unknown"
    await server.gcode("test", "PRIVATE_EXTENSION", params={"lane": "A B"}, transport="http")
    assert json.loads(s.calls[-1][2])["script"] == 'PRIVATE_EXTENSION LANE="A B"'


async def test_split_reads_and_unavailable_runtime(sim, monkeypatch):
    s, p = sim
    old = p.query

    async def query(fields):
        if list(fields) == ["configfile"]:
            return await old(fields)
        raise Failure("unsupported object")

    monkeypatch.setattr(p, "query", query)
    row = await server.inspect_command("test", "B")
    assert row["coverage"]["separate_reads"] == ["configfile", "gcode"]
    assert row["coverage"]["sources"]["registry"]["state"] == "unavailable"
    assert row["runtime"]["error"] and row["calls"] == ["A"]


async def test_partial_sources_and_hints(sim, tmp_path, monkeypatch):
    s, p = sim
    monkeypatch.setattr(commands, "LOCAL", tmp_path)
    s.objects.pop("configfile")
    s.objects["gcode"]["commands"] = {"vendor": {"params": ["SLOT"]}, "ext": {}}
    (tmp_path / "test.handlers.json").write_text(
        json.dumps({"vendor": {"names": ["OLD"]}, "EXT": {"names": ["GATE"]}, "STALE": {}})
    )
    old = p.request

    async def req(path, *a, **kw):
        if path.endswith("/help"):
            raise Failure("unsupported")
        return await old(path, *a, **kw)

    monkeypatch.setattr(p, "request", req)
    row = await server.inspect_command("test", "vendor")
    assert row["parameters"] == ["SLOT"]
    assert row["coverage"]["unconfirmed_handlers"] == 1
    assert (await server.inspect_command("test", "a"))["reported_by"] == ["object"]
    assert (await server.inspect_command("test", "ext"))["parameters"]["names"] == ["GATE"]
    assert not (await server.inspect_command("test", "STALE"))["advertised"]


async def test_process_lock_and_release(sim):
    _, p = sim
    child = subprocess.Popen(
        [
            sys._base_executable,
            "-c",
            'from fleet.locking import lease\nwith lease("files:http://sim"):\n print("locked",flush=True)\n input()',
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert child.stdout.readline().strip() == "locked"
        for op in [
            files.save_config(p, "printer.cfg", b"one"),
            files.restore(p, "ignored"),
            server.file_manager("test", "delete", "config/printer.cfg"),
            server.moonraker("test", "/server/files/move", "POST"),
        ]:
            with pytest.raises(Busy):
                await op
        assert (await server.fleet_status())["printers"]["test"]["job"] == "printing"
        other = Printer("other", {"url": "http://other"})
        with other.edit():
            pass
        await other.http.aclose()
    finally:
        child.kill()
        child.stdin.close()
        child.wait()
    assert (await files.save_config(p, "printer.cfg", b"two"))["verified"]


async def test_second_writer_stale(sim):
    s, p = sim
    original = files.digest(s.disk["config/printer.cfg"])
    assert (await files.save_config(p, "printer.cfg", b"one", original))["verified"]
    with pytest.raises(Failure, match="changed"):
        await files.save_config(p, "printer.cfg", b"two", original)
    assert s.disk["config/printer.cfg"] == b"one"


async def test_object_only_with_other_sources_populated(sim):
    s, p = sim
    s.objects["gcode_macro Vendor_Only"] = {"rate": 5}
    row = await server.inspect_command("test", "VENDOR_ONLY")
    assert row["reported_by"] == ["object"]
    assert not row["definition_loaded"]
    assert row["runtime"]["gcode_macro Vendor_Only"]["rate"] == 5
    assert row["coverage"]["macro_objects_without_definition"] == 1
    assert row["coverage"]["sources"]["help"]["state"] == "available"
