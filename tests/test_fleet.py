import asyncio
import json
from urllib.parse import unquote

import httpx
import pytest
from websockets.asyncio.server import serve

import server
from fleet import actions, diagnostics, discovery, files
from fleet.transport import Failure, Fleet, Printer, collect


class Simulator:
    def __init__(self):
        self.calls = []
        self.disk = {
            "config/printer.cfg": b"[include rules/*.cfg]\n[include unused/*.cfg]\n[extruder]\nmax_temp: 250",
            "config/rules/a.cfg": b"[gcode_macro A]\ngcode: B\n",
        }
        self.objects = {
            "webhooks": {"state": "ready"},
            "print_stats": {"state": "printing", "print_duration": 50},
            "virtual_sdcard": {"progress": 0.25},
            "gcode": {"commands": {"G1": {}, "A": {}, "B": {}}},
            "configfile": {
                "config": {
                    "gcode_macro A": {"gcode": "B X={params.X|default(5)}\n", "variable_i": "7"},
                    "gcode_macro B": {"gcode": "A"},
                }
            },
            "gcode_macro A": {"i": 8},
        }
        self.fail = False

    async def handle(self, req):
        path = unquote(req.url.path)
        self.calls.append((req.method, path, req.content))
        if self.fail:
            raise httpx.ReadTimeout("unknown")
        res = "ok"
        if path == "/printer/objects/query":
            fields = json.loads(req.content)["objects"]
            res = {"status": {k: v for k, v in self.objects.items() if k in fields}}
        elif path == "/printer/objects/list":
            res = {"objects": list(self.objects)}
        elif path == "/printer/gcode/help":
            res = {"A": "demo"}
        elif path == "/printer/info":
            res = {"config_file": "/cfg/printer.cfg"}
        elif path == "/server/files/roots":
            res = [{"name": "config", "path": "/cfg"}]
        elif path == "/server/files/list":
            res = [{"path": k[7:], "size": len(v), "modified": 1} for k, v in self.disk.items()]
        elif path == "/server/files/upload":
            from email.parser import BytesParser
            from email.policy import default

            parts = BytesParser(policy=default).parsebytes(
                ("Content-Type: " + req.headers["content-type"] + "\r\n\r\n").encode() + req.content
            )
            form = {p.get_param("name", header="content-disposition"): p for p in parts.iter_parts()}
            name = "/".join(
                x
                for x in [
                    form["root"].get_content(),
                    form["path"].get_content(),
                    form["file"].get_filename(),
                ]
                if x
            )
            self.disk[name] = form["file"].get_payload(decode=True)
        elif path.startswith("/server/files/"):
            key = path[14:]
            if req.method == "DELETE":
                del self.disk[key]
            else:
                return httpx.Response(200, content=self.disk[key])
        elif path == "/server/gcode_store":
            res = {
                "gcode_store": [
                    {"time": 123, "message": "!! AFC failed"},
                    {"time": 456, "message": "start"},
                ]
            }
        elif path == "/server/history/list":
            res = {"jobs": [{"status": "completed"}, {"status": "error"}]}
        elif path == "/redirect":
            return httpx.Response(307, headers={"location": "http://invalid.test"})
        elif path == "/reject":
            return httpx.Response(403, json={"error": {"message": "denied"}})
        elif path == "/server/info":
            res = {"components": []}
        return httpx.Response(200, json={"result": res})


@pytest.fixture
async def sim(monkeypatch, tmp_path):
    s = Simulator()
    p = Printer("test", {"url": "http://sim"}, httpx.MockTransport(s.handle))
    monkeypatch.setattr(files, "LOCAL", tmp_path)

    async def get(name):
        assert name == "test"
        return p

    async def load():
        return {"test": p}

    monkeypatch.setattr(server.fleet, "load", load)
    monkeypatch.setattr(server.fleet, "get", get)
    yield s, p
    await p.http.aclose()


async def test_discovery_and_cache(sim):
    s, p = sim
    row = await server.inspect_command("test", "a", True)
    assert row["parameters"]["X"]["default_expression"] == "5"
    assert row["graph"] == {"A": ["B"], "B": ["A"]}
    assert row["runtime"]["gcode_macro A"]["i"] == 8
    assert row["disk_locations"]
    n = len(s.calls)
    assert (await server.discover("test", "macros"))["items"] == ["A", "B"]
    assert len(s.calls) == n
    s.objects["gcode"]["commands"]["NEW_EXTENSION"] = {}
    assert "NEW_EXTENSION" in (await server.discover("test", "commands", refresh=True))["items"]


async def test_legacy_registry(sim):
    s, p = sim
    del s.objects["gcode"]
    result = await discovery.catalog(p)
    assert not result["registry"] and "B" in result["commands"]


async def test_status(sim):
    s, p = sim
    assert (await server.fleet_status())["printers"]["test"]["linear_eta_seconds"] == 150
    assert len(s.calls) == 1


@pytest.mark.parametrize("action,path", actions.ROUTES.items())
async def test_native_controls(sim, action, path):
    s, p = sim
    assert (await server.control("test", action, {"service": "demo"}))["acknowledged"]
    assert s.calls[0][:2] == ("DELETE" if action == "queue_delete" else "POST", path)
    assert len(s.calls) == 1


@pytest.mark.parametrize(
    "script,params,expected",
    [
        ("G1", {"x": 1, "y": 2}, "G1 X1 Y2"),
        ("T3", {}, "T3"),
        ("MY_EXT", {"a": "hello world"}, 'MY_EXT A="hello world"'),
        ("MMU_LOAD\nM400", {}, "MMU_LOAD\nM400"),
    ],
)
async def test_script(sim, script, params, expected):
    s, p = sim
    r = await server.gcode("test", script, params, True, {"webhooks": None}, transport="http")
    assert json.loads(s.calls[0][2])["script"] == expected + "\nM400"
    assert r["motion_barrier_acknowledged"] and "observed_after" in r


async def test_no_replay(sim):
    s, p = sim
    s.fail = True
    with pytest.raises(Failure, match="unknown"):
        await server.control("test", "pause")
    assert len(s.calls) == 1
    s.fail = False
    for url in ("/redirect", "/reject"):
        with pytest.raises(Failure):
            await p.request(url)
    assert len(s.calls) == 3
    assert (await server.fleet_status())["printers"]["test"]["klipper"] == "ready"


async def test_config_and_restore(sim):
    s, p = sim
    tree = await files.hierarchy(p)
    assert not tree["missing"] and tree["empty_globs"]
    backup = (await server.backup_config())["test"]
    assert backup["count"] == 2 and backup["complete"]
    prior = s.disk.copy()
    with pytest.raises(Failure):
        await files.save_config(p, "printer.cfg", b"new", "mismatch")
    assert s.disk == prior
    res = await server.configuration("test", "write", "rules/a.cfg", text="[new]\nsize: 42")
    assert res["verified"]
    assert (await server.configuration("test", "restore", backup_id=backup["backup_id"]))["complete"]
    assert s.disk == prior
    folder = files.archive(p) / backup["backup_id"]
    (folder / files.digest(prior["config/printer.cfg"])).write_bytes(b"corrupt")
    with pytest.raises(Failure):
        await files.restore(p, backup["backup_id"])


async def test_syntax(sim):
    s, p = sim
    tree = await files.hierarchy(
        p, proposed={"printer.cfg": "[include printer.cfg]\n[include missing.cfg]\n[bad"}
    )
    assert tree["missing"] and any("cycle" in x for x in tree["review"])


async def test_files(sim):
    path = "gcodes/folder/test 1.gcode"
    await server.file_manager("test", "upload", path, text="G28\nM400")
    assert (await server.file_manager("test", "read", path, search="M400"))["total"] == 1
    await server.file_manager("test", "delete", path)
    assert path not in sim[0].disk
    with pytest.raises(ValueError):
        await files.download(sim[1], "../bad")


async def test_jobs_logs(sim):
    assert (await server.history("test"))["counts"] == {"completed": 1, "error": 1}
    assert (await server.logs("test", severity="!!", component="AFC", before=200))["total"] == 1
    assert (await server.logs("test", pattern="AFC", since=200))["total"] == 0
    assert "toolchange" in (await server.diagnose("test", "toolchange"))["leads_only"]


def test_mmu():
    result = discovery.filament(
        {
            "AFC": {"current_load": None},
            "AFC_lane lane1": {"spool_id": 5, "prep": False, "tool_loaded": False},
        }
    )
    assert result["lanes"][0]["spool_id"] and not result["lanes"][0]["tool_loaded"]
    row = discovery.filament(
        {"mmu": {"gate": 1, "ttg_map": [1, 0], "gate_status": [1, -1], "filament": "Unloaded"}}
    )
    assert row["lanes"][1]["gate_status"] == -1 and row["selection"]["filament"] == "Unloaded"


def test_mesh():
    assert diagnostics.mesh_summary({"probed_matrix": [[0, 0.1], [-0.1, 0]]})["span_mm"] == 0.2
    assert not diagnostics.mesh_summary({})["available"]


async def test_socket():
    async def handle(ws):
        async for msg in ws:
            call = json.loads(msg)
            await ws.send(json.dumps({"method": "notify_gcode_response", "params": ["ok"]}))
            result = "ok" if call["method"] == "printer.gcode.script" else call["method"]
            await ws.send(json.dumps({"id": call["id"], "result": result}))

    async with serve(handle, "127.0.0.1", 0) as svc:
        p = Printer("test", {"url": f"http://127.0.0.1:{svc.sockets[0].getsockname()[1]}"})
        r = await actions.execute(p, "G28")
        assert r["notifications"][0]["method"] == "notify_gcode_response"
        assert (await p.rpc("server.info", follow=("printer.info", {})))["followup"] == "printer.info"
        await p.http.aclose()


async def test_fleet_reload(tmp_path):
    cfg = tmp_path / "profiles.json"
    cfg.write_text('{"one":{"url":"http://localhost"}}')
    f = Fleet(cfg)
    one = await f.get("one")
    await asyncio.sleep(0.01)
    cfg.write_text('{"one":{"url":"http://localhost"},"two":{"url":"http://localhost"}}')
    assert await f.get("one") is one
    r = await collect({"two": f.get("two"), "missing": f.get("bad")})
    assert "error" in r["missing"] and r["two"].name == "two"
    await f.close()
