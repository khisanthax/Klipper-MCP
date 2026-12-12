import asyncio
import json

import httpx
import pytest
from test_fleet import sim as sim
from websockets.asyncio.server import serve

import server
from fleet import actions, diagnostics, files, workflows
from fleet.transport import Failure, Fleet, Printer


async def test_multi_id_delete(sim):
    s, p = sim
    seen = []

    async def hook(req):
        seen.append(req.url.params["job_ids"])

    p.http.event_hooks = {"request": [hook]}
    await server.control("test", "queue_delete", {"job_ids": ["a", "b"]})
    assert seen == ["a,b"]


async def test_duplicate_profile(tmp_path):
    path = tmp_path / "profiles.json"
    path.write_text('{"one":{},"one":{}}')
    with pytest.raises(Failure):
        await Fleet(path).load()


async def test_parallel_edits(sim):
    s, p = sim
    expected = files.digest(s.disk["config/printer.cfg"])
    results = await asyncio.gather(
        *(files.save_config(p, "printer.cfg", value, expected) for value in (b"one", b"two")),
        return_exceptions=True,
    )
    assert sum(isinstance(r, Failure) for r in results) == 1
    assert sum(path.endswith("/upload") for _, path, _ in s.calls) == 1


async def test_verification(sim):
    s, p = sim
    assert (await server.configuration("test", "verify", expected={"gcode_macro A": {"variable_i": 7}}))[
        "verified"
    ]
    assert not (await workflows.verify(p, {"missing": {"foo": "bar"}}, 0))["verified"]
    assert not (await server.configuration("test", "compare_loaded", other_printer="test"))["total"]
    tree = await server.configuration("test", "check", "off-tree.cfg", text="invalid!")
    assert tree["standalone"]["review"]


async def test_offline_diagnostic(sim):
    s, p = sim
    s.fail = True
    obs = (await diagnostics.diagnose(p, "toolchange"))["observations"]
    assert "error" in obs["discovery"] and "error" in obs["current"]


async def test_no_spool_writes(sim):
    s, p = sim
    s.objects["AFC"] = {"current_lane": "lane2"}
    s.objects["AFC_lane lane2"] = {"name": "lane2", "prep": True, "tool_loaded": False, "spool_id": 9}
    assert (await server.filament("test"))["lanes"][0]["tool_loaded"] is False
    assert all(method == "GET" or path == "/printer/objects/query" for method, path, _ in s.calls)


async def test_trends(sim):
    rows = [
        {"message": "Error during toolchange #43"},
        {"message": "tool change number 43 failed"},
        {"message": "!! stopped"},
    ]
    assert workflows.changes(rows) == {
        "error_lines_by_explicit_change_number": {"43": 2},
        "other_error_lines": 1,
    }
    assert (await server.trends("test"))["statuses"]["error"] == 1


async def test_camera_isolation():
    async def handle(req):
        if req.url.host == "cam":
            assert "x-api-key" not in req.headers
            return httpx.Response(200, content=b"fake", headers={"content-type": "image/jpeg"})
        return httpx.Response(
            200,
            json={
                "result": {"webcams": [{"name": "test", "snapshot_url": "http://cam/webrtc.html?src=fake"}]}
            },
        )

    p = Printer("unit", {"url": "http://sim"}, httpx.MockTransport(handle))
    p.headers["X-Api-Key"] = "fake"
    assert (await files.camera(p, "test"))[0] == b"fake"
    await p.http.aclose()


@pytest.mark.parametrize("mode", ["close", "error", "delay"])
async def test_uncertain_socket(mode):
    sent = []

    async def handler(ws):
        sent.append(json.loads(await ws.recv()))
        if mode == "delay":
            await asyncio.sleep(0.25)
        if mode == "error":
            await ws.send(json.dumps({"id": 1, "error": {"message": "rejected"}}))
        await ws.close()

    async with serve(handler, "127.0.0.1", 0) as svc:
        p = Printer("test", {"url": f"http://127.0.0.1:{svc.sockets[0].getsockname()[1]}"})
        with pytest.raises(Failure, match="rejected" if mode == "error" else "unknown"):
            await actions.execute(p, "G1 X1", timeout=0.12)
        assert len(sent) == 1
        await p.http.aclose()


@pytest.mark.parametrize(
    "action,args,expected",
    [
        ("home", {"axes": "xz"}, "G28 X Z"),
        ("move", {"x": 12, "y": 15}, "G90\nM82\nG1 X12 Y15"),
        ("extrude", {"e": -2, "f": 100}, "G91\nM83\nG1 E-2 F100"),
        (
            "heat",
            {"heater": "extruder", "target": 205},
            "SET_HEATER_TEMPERATURE HEATER=extruder TARGET=205",
        ),
        ("fan", {"value": 127}, "M106 S127"),
        ("flow", {"value": 90}, "M221 S90"),
        ("speed", {"value": 123}, "M220 S123"),
        ("tool", {"number": 3}, "T3"),
        ("cool", {}, "TURN_OFF_HEATERS"),
        ("motors_off", {}, "M84"),
        ("pid", {}, "PID_CALIBRATE"),
        ("mesh", {}, "BED_MESH_CALIBRATE"),
        ("level", {}, "QUAD_GANTRY_LEVEL"),
        ("shaper", {}, "SET_INPUT_SHAPER"),
        ("pressure", {}, "SET_PRESSURE_ADVANCE"),
        ("led", {}, "SET_LED"),
        ("resonance", {}, "TEST_RESONANCES"),
        ("probe", {}, "PROBE_CALIBRATE"),
        ("offset", {}, "SET_GCODE_OFFSET"),
        ("exclude", {}, "EXCLUDE_OBJECT"),
        ("load", {"lane": "lane3"}, "TOOL_LOAD LANE=lane3"),
        ("unload", {}, "MMU_UNLOAD"),
    ],
)
async def test_shortcuts(sim, action, args, expected):
    s, p = sim
    s.objects["AFC" if action == "load" else "mmu"] = {}
    s.objects["gcode"]["commands"].update({"TOOL_LOAD": {}, "MMU_UNLOAD": {}})

    async def rpc(method, params, timeout):
        assert method == "printer.gcode.script"
        assert expected in params["script"]
        return {"result": "ok"}

    p.rpc = rpc
    await server.control("test", action, args)


async def test_real_mcp_schema_and_dispatch(sim):
    tools = {t.name: t for t in await server.mcp.list_tools()}
    assert "trends" in tools
    for action, args in [
        ("control", {"action": "start", "params": {"filename": "test.gcode"}}),
        ("gcode", {"script": "TEST\nM400", "transport": "http"}),
        (
            "moonraker",
            {"endpoint": "/server/database/item", "method": "POST", "body": {"key": "test", "value": 42}},
        ),
    ]:
        res = await server.mcp.call_tool(action, {"printer": "test", **args})
        assert res
    assert len(sim[0].calls) == 3
