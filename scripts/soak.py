"""Repeat real stdio calls against two loopback models. Never uses installed profiles."""

import argparse
import asyncio
import json
import statistics
import sys
import tempfile
import time
from pathlib import Path
from threading import Lock, Thread

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from fleet.diagnostics import ISSUES, logs
from fleet.transport import ROOT
from scripts.demo import SimulatedMoonraker, ThreadingHTTPServer


async def labels():
    # Operator labels describe these specific fixture messages only.
    cases = [
        ("MCU shutdown", True),
        ("heater timeout", True),
        ("!! filament jam", True),
        ("lost communication with controller", True),
        ("controller stopped responding", True),
        ("temperature normal", False),
        ("no error reported", False),
        ("timeout configured to 30", False),
        ("job completed", False),
        ("heartbeat", False),
    ]

    class Console:
        async def request(self, path, params):
            return {
                "gcode_store": [{"time": idx + 1, "message": msg} for idx, (msg, _) in enumerate(cases)]
            }

    rows = await logs(Console(), "console", ISSUES)
    found = {row["message"] for row in rows["items"]}
    return {
        key: [msg for msg, label in cases if label == truth and (msg in found) == match]
        for key, truth, match in (
            ("true_positive", True, True),
            ("false_negative", True, False),
            ("false_positive", False, True),
            ("true_negative", False, False),
        )
    }


def elapsed(start):
    return round((time.perf_counter() - start) * 1000, 2)


async def run(count, bundle=None):
    class Model(SimulatedMoonraker):
        def do_POST(self):
            name = self.path.split("/")[1]
            with self.server.mutex:
                self.server.hits[name] += 1
            if name == "enclosed" and self.server.outage:
                self.rfile.read(int(self.headers["Content-Length"]))
                self.send_error(503)
            else:
                super().do_POST()

        def do_GET(self):
            if self.path == "/enclosed/server/info" and self.server.outage:
                self.server.hits["fallback"] += 1
                self.send_error(502)
            else:
                self.send_error(404)

    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), Model) as server:
        server.mutex = Lock()
        server.hits = {"bench": 0, "enclosed": 0}
        server.outage = False
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            profiles = Path(tmp) / "printers.json"
            profiles.write_text(
                json.dumps({k: {"url": f"http://127.0.0.1:{server.server_port}/{k}"} for k in server.hits})
            )
            server.hits["fallback"] = 0
            command = StdioServerParameters(
                command=str(bundle / "python.exe" if bundle else sys.executable),
                args=["-B", str((bundle or ROOT) / "server.py")],
                env={"KLIPPER_PROFILES": str(profiles), "KLIPPER_DATA": tmp},
                cwd=tmp,
            )
            start = time.perf_counter()
            async with stdio_client(command) as io, ClientSession(*io) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert len(tools.tools) == 18
                setup = elapsed(start)
                durations = []
                sizes = []
                outages = recoveries = 0
                for i in range(count):
                    previous = server.outage
                    server.outage = i % 20 == 18
                    clock = time.perf_counter()
                    result = await session.call_tool("fleet_status", {})
                    durations.append(elapsed(clock))
                    assert not result.isError and result.structuredContent
                    data = result.structuredContent["printers"]
                    assert data["bench"]["job"] == "standby"
                    if server.outage:
                        assert "HTTP 503" in data["enclosed"]["query_error"], data["enclosed"]
                        assert "HTTP 502" in data["enclosed"]["error"]
                        outages += 1
                    else:
                        assert data["enclosed"]["job"] == "printing"
                        recoveries += int(previous)
                    sizes.append(len(json.dumps(result.structuredContent, separators=(",", ":")).encode()))
                assert server.hits == {"bench": count, "enclosed": count, "fallback": count // 20}
                return {
                    "simulation": True,
                    "setup_and_list_ms": setup,
                    "calls": count,
                    "http": server.hits,
                    "outages": outages,
                    "next_call_recoveries": recoveries,
                    "first_ms": durations[0],
                    "warm_median_ms": statistics.median(durations[1:]),
                    "warm_p95_ms": round(
                        statistics.quantiles(durations[1:], n=20, method="inclusive")[18], 2
                    ),
                    "structured_json_median_bytes": statistics.median(sizes),
                    "keyword_cases": await labels(),
                }
        finally:
            server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calls", type=int, default=500)
    parser.add_argument("--bundle", type=Path)
    args = parser.parse_args()
    if args.calls < 20 or args.calls % 20:
        parser.error("Use a positive multiple of 20 for complete outage and recovery cycles.")
    print(
        json.dumps(asyncio.run(run(args.calls, args.bundle.resolve() if args.bundle else None)), indent=2)
    )
