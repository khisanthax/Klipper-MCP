"""Two real stdio servers, one profile file and a loopback file endpoint."""

import asyncio
import json
import sys
from contextlib import AsyncExitStack
from http.server import ThreadingHTTPServer
from threading import Event, Thread

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from fleet.files import digest
from fleet.transport import ROOT
from scripts.demo import SimulatedMoonraker


async def test_two_servers_coordinate_file_writes(tmp_path):
    started = Event()
    release = Event()
    writes = []
    contents = [b"original"]

    class Handler(SimulatedMoonraker):
        def reply(self, payload):
            self.send_response(200)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            if self.path.startswith("/server/files/list?"):
                self.reply(b'{"result":[{"path":"printer.cfg"}]}')
            elif self.path == "/server/files/config/printer.cfg":
                self.reply(contents[0])
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path != "/server/files/upload":
                return super().do_POST()
            data = self.rfile.read(int(self.headers["Content-Length"]))
            writes.append(data)
            started.set()
            if not release.wait(20):
                self.send_error(503)
                return
            contents[0] = b"first" if b"first" in data else b"second"
            self.reply(b'{"result":{"action":"modify_file"}}')

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
        Thread(target=http.serve_forever, daemon=True).start()
        profile = tmp_path / "printers.json"
        url = f"http://127.0.0.1:{http.server_port}"
        profile.write_text(json.dumps({"bench": {"url": url}, "duplicate": {"url": url + "/"}}))
        params = StdioServerParameters(
            command=sys.executable,
            args=["-B", str(ROOT / "server.py")],
            env={
                "KLIPPER_PROFILES": str(profile),
                "KLIPPER_DATA": str(tmp_path),
                "HOME": str(tmp_path),
                "USERPROFILE": str(tmp_path),
            },
        )

        async def client(stack):
            streams = await stack.enter_async_context(stdio_client(params))
            cli = await stack.enter_async_context(ClientSession(*streams))
            await cli.initialize()
            return cli

        async def write(cli, printer, value):
            return await cli.call_tool(
                "configuration",
                dict(
                    printer=printer,
                    action="write",
                    path="printer.cfg",
                    text=value,
                    expected_sha256=digest(b"original"),
                ),
            )

        try:
            async with AsyncExitStack() as stack:
                a, b = await client(stack), await client(stack)
                first = asyncio.create_task(write(a, "bench", "first"))
                try:
                    assert await asyncio.to_thread(started.wait, 10)
                    concurrent = await write(b, "duplicate", "second")
                    assert concurrent.isError and "Write in progress" in concurrent.content[0].text
                    read = await b.call_tool("fleet_status", {"printer": "bench"})
                    assert read.structuredContent["printers"]["bench"]["job"] == "standby"
                finally:
                    release.set()
                result = await first
                assert result.structuredContent["verified"]
                stale = await write(b, "bench", "second")
                assert stale.isError and "changed since inspection" in stale.content[0].text
                assert len(writes) == 1 and contents == [b"first"]
                assert list((tmp_path / "backups" / "bench").glob("*/" + digest(b"original")))
        finally:
            release.set()
            http.shutdown()
