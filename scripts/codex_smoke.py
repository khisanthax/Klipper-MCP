"""Start a fresh, ephemeral Codex app-server thread. No model turn or printer write."""

import argparse
import json
import queue
import subprocess
import threading
import time
from pathlib import Path


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--ssh-profile", help="Also run hostname on this configured profile")
    args = cli.parse_args()
    proc = subprocess.Popen(
        ["codex", "app-server"], stdin=-1, stdout=-1, stderr=subprocess.DEVNULL, text=True, encoding="utf8"
    )
    events = queue.Queue()

    def read():
        for line in proc.stdout:
            events.put(json.loads(line))

    threading.Thread(target=read, daemon=True).start()

    def call(method, params, notify=False):
        ident = time.time_ns() // 10000
        data = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            data["id"] = ident
        proc.stdin.write(json.dumps(data) + "\n")
        proc.stdin.flush()
        if notify:
            return
        while True:
            msg = events.get(timeout=70)
            if msg.get("id") != ident:
                continue
            if "error" in msg:
                raise RuntimeError(str(msg["error"])[:300])
            return msg["result"]

    try:
        call(
            "initialize",
            {
                "clientInfo": {"name": "fleet_check", "title": "Fleet validation", "version": "1"},
                "capabilities": {"experimentalApi": True},
            },
        )
        call("initialized", {}, True)
        thread = call("thread/start", {"cwd": str(Path(__file__).resolve().parents[1]), "ephemeral": True})[
            "thread"
        ]["id"]
        name = "klipper_fleet"
        for _ in range(8):
            data = call(
                "mcpServerStatus/list",
                {"threadId": thread, "serverName": name, "detail": "toolsAndAuthOnly"},
            )
            rows = [s for s in data["data"] if s["name"] == name]
            if rows and rows[0]["tools"]:
                break
            time.sleep(1)
        if not rows or not rows[0]["tools"]:
            raise RuntimeError("Server not discovered by Codex")
        print("Codex tools", sorted(rows[0]["tools"]))
        result = call(
            "mcpServer/tool/call",
            {"threadId": thread, "server": name, "tool": "fleet_status", "arguments": {}},
        )
        if result.get("isError"):
            raise RuntimeError("Codex tool invocation failed")
        status = result.get("structuredContent") or json.loads(result["content"][0]["text"])
        print(status["utc"], {k: (r.get("klipper"), r.get("job")) for k, r in status["printers"].items()})
        if args.ssh_profile:
            ssh = call(
                "mcpServer/tool/call",
                {
                    "threadId": thread,
                    "server": name,
                    "tool": "host_command",
                    "arguments": {"printer": args.ssh_profile, "command": "hostname"},
                },
            )
            evidence = ssh.get("structuredContent") or json.loads(ssh["content"][0]["text"])
            print("Codex SSH exit code", evidence.get("exit_code"))
            assert evidence["exit_code"] == 0
        assert status["printers"] and all(
            "klipper" in v and "query_error" not in v for v in status["printers"].values()
        )
    finally:
        proc.stdin.close()
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.terminate()


if __name__ == "__main__":
    main()
