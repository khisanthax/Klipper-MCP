"""Read-only qualification via a real stdio subprocess. Persist booleans and counts only."""

import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from fleet.transport import LOCAL, PROFILES, ROOT
from scripts.client_env import client_env


async def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    outcomes = {}
    async with (
        stdio_client(
            StdioServerParameters(
                env=client_env(), command=sys.executable, args=["-B", str(ROOT / "server.py")]
            )
        ) as streams,
        ClientSession(*streams) as s,
    ):
        init = await s.initialize()
        print("Negotiated", init.protocolVersion)
        tools = await s.list_tools()
        print(len(tools.tools), "tools")

        async def invoke(name, arguments):
            result = await s.call_tool(name, arguments)
            if result.isError:
                raise RuntimeError(name)
            if name == "snapshot":
                return result.content[0].type == "image" and len(result.content[0].data) > 1000
            assert result.structuredContent is not None, name
            return result.structuredContent

        live = (await invoke("fleet_status", {}))["printers"]
        profiles = json.loads(PROFILES.read_text(encoding="utf-8-sig"))
        assert live.keys() == profiles.keys()

        async def probe(n):
            checks = {"status": live[n].get("klipper") is not None and "query_error" not in live[n]}

            async def check(tag, name, args, test):
                try:
                    data = await invoke(name, {"printer": n, **args})
                    checks[tag] = bool(test(data))
                except Exception as exc:
                    print(n, tag, type(exc).__name__)
                    checks[tag] = False

            await check("overview", "discover", {}, lambda v: v["commands"] and not v["errors"])
            await check(
                "fields",
                "discover",
                {"kind": "fields", "search": "^toolhead$"},
                lambda v: "position" in v["fields"]["toolhead"],
            )
            await check(
                "macro",
                "inspect_command",
                {"name": "PAUSE", "locate": True},
                lambda v: v.get("definition") and v.get("disk_locations"),
            )
            await check(
                "objects",
                "query_objects",
                {"objects": {"webhooks": ["state"]}},
                lambda v: v["status"]["webhooks"]["state"],
            )
            await check(
                "subscribe",
                "query_objects",
                {"objects": {"webhooks": ["state"]}, "watch_seconds": 0.15},
                lambda v: v["result"]["status"]["webhooks"]["state"],
            )
            await check(
                "rpc", "moonraker", {"endpoint": "server.info"}, lambda v: v["result"]["components"]
            )
            for path in [
                "/server/info",
                "/server/config",
                "/server/files/roots",
                "/server/history/totals",
                "/server/job_queue/status",
                "/server/webcams/list",
                "/machine/system_info",
                "/machine/proc_stats",
                "/server/database/list",
                "/server/temperature_store",
                "/server/extensions/list",
                "/machine/update/status",
            ]:
                await check(
                    path,
                    "moonraker",
                    {
                        "endpoint": path,
                        "params": {"refresh": "false"} if path.endswith("update/status") else None,
                    },
                    lambda v: v.get("result") is not None,
                )
            await check("lanes", "filament", {}, lambda v: "feed_evidence" in v)
            for topic in ["toolchange", "first_layer", "communications", "services"]:
                await check(
                    topic,
                    "diagnose",
                    {"topic": topic},
                    lambda v: all(
                        "error" not in row for row in v["observations"].values() if isinstance(row, dict)
                    ),
                )
            await check("log", "logs", {"source": "klippy", "limit": 2}, lambda v: v["total"] > 0)
            await check("jobs", "history", {"limit": 3}, lambda v: "jobs" in v)
            await check("trends", "trends", {}, lambda v: not v["errors"])
            await check("mesh", "bed_mesh", {}, lambda v: "samples" in v or v.get("available") is False)
            await check(
                "read",
                "file_manager",
                {"action": "read", "path": "config/printer.cfg", "limit": 2},
                lambda v: v["size"] > 0,
            )
            await check(
                "config",
                "configuration",
                {"action": "check", "limit": 1},
                lambda v: v["files"] and not v["missing"],
            )
            await check("snapshot", "snapshot", {}, bool)
            if profiles[n].get("ssh"):
                await check("ssh", "host_command", {"command": "hostname"}, lambda v: v["exit_code"] == 0)
            if profiles[n].get("history"):
                await check(
                    "archive",
                    "configuration",
                    {"action": "history", "limit": 1},
                    lambda v: v["exit_code"] == 0 and v["stdout"],
                )
            print(
                n,
                sum(checks.values()),
                "/",
                len(checks),
                [k for k, v in checks.items() if not v],
                flush=True,
            )
            outcomes[n] = checks

        for n in profiles:
            await probe(n)
    (LOCAL / "qualification.json").write_text(json.dumps(outcomes, indent=2) + "\n")
    if not all(all(v.values()) for v in outcomes.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
