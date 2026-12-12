"""Exercise failures and next-request recovery. All peers are local fixtures."""

import asyncio
import json

import httpx
import pytest
from websockets.asyncio.server import serve

from fleet import actions, discovery
from fleet.transport import Failure, Fleet, Printer


@pytest.mark.parametrize("status", [{}, None, {"webhooks": None}])
async def test_unusable_status_uses_live_fallback(status):
    responses = [
        {"status": status},
        {"klippy_state": "disconnected"},
        {"status": {"webhooks": {"state": "ready"}}},
    ]

    def handle(request):
        return httpx.Response(200, json={"result": responses.pop(0)})

    p = Printer("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    try:
        p.cache["stale"] = (1, True)
        result = await discovery.status(p)
        assert "query_error" in result and result["klipper"] == "disconnected"
        assert not p.cache
        assert (await discovery.status(p))["klipper"] == "ready"
        assert not responses
    finally:
        await p.http.aclose()


@pytest.mark.parametrize(
    "envelope", [{}, {"result": None}, {"result": False}, {"result": {"message": "script queued"}}]
)
async def test_uncertain_http_script_does_not_claim_success(envelope):
    calls = []

    def handle(r):
        calls.append(r.url.path)
        return httpx.Response(200, json=envelope)

    p = Printer("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    try:
        with pytest.raises(Failure, match="unknown"):
            await actions.execute(p, "TEST_MARKER", transport="http")
        assert calls == ["/printer/gcode/script"]
    finally:
        await p.http.aclose()


async def test_script_reply_integrity_over_repeated_connections():
    calls = []
    replies = [{"id": 1}, {"id": True, "result": "ok"}, {"id": 1, "result": None}, None]

    async def handler(ws):
        call = json.loads(await ws.recv())
        calls.append(call["method"])
        if call["method"] == "server.info":
            await ws.send(json.dumps({"id": 1, "result": {"klippy_state": "ready"}}))
            return
        reply = replies[(len(calls) // 2) % len(replies)]
        if reply is not None:
            await ws.send(json.dumps(reply))

    async with serve(handler, "127.0.0.1", 0) as svc:
        p = Printer("demo", {"url": f"http://127.0.0.1:{svc.sockets[0].getsockname()[1]}"})
        try:
            for _ in range(24):
                with pytest.raises(Failure, match="unknown"):
                    await actions.execute(p, "TEST_MARKER", timeout=2)
                assert (await p.rpc("server.info"))["result"]["klippy_state"] == "ready"
            assert calls == ["printer.gcode.script", "server.info"] * 24
        finally:
            await p.http.aclose()


async def test_replacing_profile_does_not_cancel_a_submitted_request(tmp_path):
    started = asyncio.Event()
    release = asyncio.Event()
    calls = []

    async def serve_request(reader, writer):
        try:
            calls.append(await reader.readuntil(b"\r\n\r\n"))
            started.set()
            await release.wait()
            writer.write(
                b'HTTP/1.1 200 OK\r\nContent-Length: 15\r\nConnection: close\r\n\r\n{"result":"ok"}'
            )
            await writer.drain()
        finally:
            writer.close()

    async with await asyncio.start_server(serve_request, "127.0.0.1", 0) as svc:
        path = tmp_path / "test.json"
        url = f"http://127.0.0.1:{svc.sockets[0].getsockname()[1]}"
        path.write_text(json.dumps({"unit": {"url": url}}))
        fleet = Fleet(path)
        original = await fleet.get("unit")
        task = asyncio.create_task(original.request("/fixture", "POST"))
        try:
            await asyncio.wait_for(started.wait(), 3)
            path.write_text(json.dumps({"unit": {"url": url + "/new"}}))
            replacement = await fleet.get("unit")
            assert replacement is not original
            release.set()
            assert await task == "ok" and len(calls) == 1
            assert original.http.is_closed and not replacement.http.is_closed
        finally:
            release.set()
            await asyncio.gather(task, return_exceptions=True)
            await fleet.close()


@pytest.mark.parametrize(
    ("progress", "secondary", "duration", "expected"),
    [(0, 0.7, 120, 0), ("pending", 0.3, "unknown", 0.3), (0.5, None, -10, 0.5), (True, None, 120, None)],
)
async def test_partial_progress_keeps_job_without_false_eta(progress, secondary, duration, expected):
    def handle(r):
        status = {
            "print_stats": {"state": "printing", "print_duration": duration},
            "display_status": {"progress": progress},
            "virtual_sdcard": {"progress": secondary},
        }
        return httpx.Response(200, json={"result": {"status": status}})

    p = Printer("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    try:
        result = await discovery.status(p)
        assert result["job"] == "printing" and result.get("progress") == expected
        assert "linear_eta_seconds" not in result
    finally:
        await p.http.aclose()


async def test_retired_profile_never_starts_another_operation(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Unexpected dispatch")

    monkeypatch.setattr("fleet.transport.connect", forbidden)
    monkeypatch.setattr(asyncio, "create_subprocess_exec", forbidden)
    p = Printer("demo", {"url": "http://fixture.invalid", "ssh": "demo"}, httpx.MockTransport(forbidden))
    await p.retire()
    for invoke in [lambda: p.request("/fixture"), lambda: p.rpc("server.info"), lambda: p.ssh("fixture")]:
        with pytest.raises(Failure, match="Profile changed"):
            await invoke()


async def test_unparseable_http_script_result_is_unknown():
    calls = []

    def handle(r):
        calls.append(r.method)
        return httpx.Response(200, text="<html>lost response</html>")

    p = Printer("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    try:
        with pytest.raises(Failure, match="unknown"):
            await actions.execute(p, "TEST_MARKER", transport="http")
        assert calls == ["POST"]
    finally:
        await p.http.aclose()
