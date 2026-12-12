"""Run a fresh server against two synthetic printers reachable only on loopback."""

import asyncio
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from fleet.transport import ROOT


class SimulatedMoonraker(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if not self.path.endswith("/printer/objects/query"):
            self.send_error(404)
            return
        requested = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["objects"]
        active = self.path.startswith("/enclosed/")
        objects = {
            "webhooks": {"state": "ready"},
            "print_stats": {
                "state": "printing" if active else "standby",
                "filename": "demo.gcode" if active else "",
                "print_duration": 300 if active else 0,
            },
            "virtual_sdcard": {"progress": 0.25 if active else 0.0},
            "extruder": {"temperature": 204.8 if active else 22.1, "target": 205 if active else 0},
        }
        data = json.dumps(
            {"result": {"status": {name: objects[name] for name in requested if name in objects}}}
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


async def run(launch=None):
    with TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), SimulatedMoonraker) as mock:
        Thread(target=mock.serve_forever, daemon=True).start()
        try:
            path = Path(tmp) / "printers.json"
            path.write_text(
                json.dumps(
                    {
                        key: {"url": f"http://127.0.0.1:{mock.server_port}/{key}"}
                        for key in ("bench", "enclosed")
                    }
                )
            )
            params = StdioServerParameters(
                command=sys.executable,
                args=["-B", str(ROOT / "server.py")],
                env={"KLIPPER_PROFILES": str(path)},
            )
            if launch is not None:
                params = launch(path)
            async with stdio_client(params) as streams, ClientSession(*streams) as client:
                await client.initialize()
                tools = await client.list_tools()
                result = await client.call_tool("fleet_status", {})
                if result.isError or not result.structuredContent:
                    raise RuntimeError("No structured fleet response")
                return {
                    "simulation": True,
                    "tools": sorted(t.name for t in tools.tools),
                    "printers": result.structuredContent["printers"],
                }
        finally:
            mock.shutdown()


if __name__ == "__main__":
    print(json.dumps(asyncio.run(run()), indent=2))
