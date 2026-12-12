"""Measure old process and new, already-connected stdio client. No filenames or payloads saved."""

import argparse
import asyncio
import json
import statistics
import subprocess
import sys
import time

import tiktoken
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from fleet.transport import LOCAL, ROOT
from scripts.client_env import client_env

OLD = r"""
import json,sys,runpy,urllib.request
count=[]
real=urllib.request.OpenerDirector.open
def instrument(*a,**kw):
    count.append(1)
    return real(*a,**kw)
urllib.request.OpenerDirector.open=instrument
sys.argv=sys.argv[1:]
try:runpy.run_path(sys.argv[0],run_name="__main__")
finally:print(len(count),file=sys.stderr)
"""
NEW = r"""
from fleet.transport import Printer
import server
@server.mcp.tool()
async def counts()->dict:
    return {k:v.requests for k,v in (await server.fleet.load()).items()}
server.mcp.run()
"""


def summarize(rows):
    return {k: round(statistics.median(r[k] for r in rows), 2) for k in rows[0]} | {"runs": len(rows)}


async def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("legacy", help="Path to a trusted compatible read-only baseline script")
    cli.add_argument("profile", help="Shared printer profile for the diagnostic sample")
    args = cli.parse_args()
    legacy = args.legacy
    LOCAL.mkdir(parents=True, exist_ok=True)
    enc = tiktoken.get_encoding("o200k_base")

    def metric(start, data, calls, success):
        duration = (time.perf_counter() - start) * 1000
        return {
            "ms": round(duration, 2),
            "http": calls,
            "compact_tokens": len(
                enc.encode(json.dumps(data, separators=(",", ":")), disallowed_special=())
            ),
            "printers_ok": success,
        }

    params = StdioServerParameters(
        env=client_env(), command=sys.executable, args=["-B", "-c", NEW], cwd=str(ROOT)
    )
    started = time.perf_counter()
    records = {"printerctl": [], "mcp": [], "mcp_toolchange": [], "printerctl_toolchange": []}
    agree = 0
    comparisons = 0
    async with stdio_client(params) as streams, ClientSession(*streams) as session:
        await session.initialize()
        startup = round((time.perf_counter() - started) * 1000)

        async def request(tool, arguments):
            result = await session.call_tool(tool, arguments)
            if result.isError:
                raise RuntimeError("MCP request failed")
            return result.structuredContent or json.loads(result.content[0].text)

        start_count = sum((await request("counts", {})).values())
        for topic, repeats in [("", 5), ("_toolchange", 3)]:
            for _ in range(repeats):
                old_args = ["diagnose", args.profile, "toolchange"] if topic else ["status"]
                started = time.perf_counter()
                proc = await asyncio.to_thread(
                    subprocess.run,
                    [sys.executable, "-B", "-c", OLD, str(legacy), *old_args],
                    capture_output=True,
                    timeout=40,
                )
                previous = json.loads(proc.stdout)
                records["printerctl" + topic].append(
                    metric(
                        started,
                        previous,
                        int(proc.stderr.splitlines()[-1]),
                        sum("error" not in row for row in previous.values()),
                    )
                )
                started = time.perf_counter()
                result = (
                    await request("diagnose", {"printer": args.profile, "topic": "toolchange"})
                    if topic
                    else await request("fleet_status", {})
                )
                success = (
                    int("error" not in result["observations"]["filament_now"])
                    if topic
                    else sum(
                        "error" not in r and "query_error" not in r for r in result["printers"].values()
                    )
                )
                measurement = metric(started, result, 0, success)
                end_count = sum((await request("counts", {})).values())
                measurement["http"] = end_count - start_count
                start_count = end_count
                records["mcp" + topic].append(measurement)
                for name, v in previous.items():
                    r = result["observations"]["current"] if topic else result["printers"].get(name, {})
                    agree += int(
                        v.get("klipper") == r.get("klipper")
                        and v.get("print_stats", {}).get("state") == r.get("job")
                        and "klipper" in r
                    )
                    comparisons += 1
    summary = {
        "startup_ms": startup,
        "matching_state_pairs": agree,
        "pairs": comparisons,
        **{k: summarize(v) for k, v in records.items()},
    }
    print(json.dumps(summary))
    (LOCAL / "measurements.json").write_text(json.dumps(records, indent=2))
    (LOCAL / "benchmark.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    asyncio.run(main())
