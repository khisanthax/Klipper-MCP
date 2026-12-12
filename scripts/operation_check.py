"""Verify three write-capable tool interfaces against disposable loopback data only."""

import argparse
import asyncio
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from fleet.transport import ROOT
from scripts.demo import SimulatedMoonraker, ThreadingHTTPServer

CONFIG = b"[printer]\nkinematics: none\n"


async def check(bundle=None):
    requests = []

    class Model(SimulatedMoonraker):
        def reply(self, body):
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            requests.append((self.path, json.loads(body or b"{}")))
            self.reply(b'{"result":"ok"}')

        def do_GET(self):
            if self.path == "/server/files/list?root=config":
                self.reply(b'{"result":[{"path":"printer.cfg"}]}')
            elif self.path == "/server/files/config/printer.cfg":
                self.reply(CONFIG)
            else:
                self.send_error(404)

    with TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), Model) as mock:
        data = Path(tmp)
        path = data / "printers.json"
        path.write_text(json.dumps({"fixture": {"url": f"http://127.0.0.1:{mock.server_port}"}}))
        params = StdioServerParameters(
            command=str(bundle / "python.exe") if bundle else sys.executable,
            args=["-B", str((bundle or ROOT) / "server.py")],
            cwd=tmp,
            env={"KLIPPER_PROFILES": str(path), "KLIPPER_DATA": tmp},
        )
        Thread(target=mock.serve_forever, daemon=True).start()
        try:
            async with stdio_client(params) as io, ClientSession(*io) as client:
                await client.initialize()
                names = {tool.name for tool in (await client.list_tools()).tools}
                assert len(names) == 18 and {"gcode", "control", "backup_config"} <= names

                async def call(tool, **kwargs):
                    reply = await client.call_tool(tool, {"printer": "fixture", **kwargs})
                    assert not reply.isError and reply.structuredContent, tool
                    return reply.structuredContent

                script = await call("gcode", script="SIM_MARKER", transport="http")
                assert script["script_acknowledged"] and not script["motion_barrier_acknowledged"]
                action = await call("control", action="pause")
                assert action["acknowledged"] and action["physical_completion"] == "unverified"
                backup = (await call("backup_config", all_files=True))["fixture"]
                assert backup["complete"] and backup["count"] == 1
                folder = data / "backups" / "fixture" / backup["backup_id"]
                expected = hashlib.sha256(CONFIG).hexdigest()
                assert json.loads((folder / "index.json").read_text()) == {"printer.cfg": expected}
                assert (folder / expected).read_bytes() == CONFIG
                assert requests == [
                    ("/printer/gcode/script", {"script": "SIM_MARKER"}),
                    ("/printer/print/pause", {}),
                ]
        finally:
            mock.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, help="Installed Windows runtime folder")
    args = parser.parse_args()
    asyncio.run(check(args.bundle.resolve() if args.bundle else None))
    print("Loopback only. 18 tools listed, one script, one pause and one verified temporary backup.")
