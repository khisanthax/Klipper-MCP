"""Native Windows CLI rehearsal with disposable settings and loopback model responses.

Each native host must discover and invoke the real server. Never send a model
request to an external provider or use a real printer profile in this check.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from installer.clients import configure, discover, runtime
from scripts.demo import SimulatedMoonraker

root = Path(__file__).resolve().parents[1]
prompt = "Call the klipper_fleet fleet_status tool once, no arguments. Report both jobs."


class PR(SimulatedMoonraker):
    def do_POST(self):
        self.server.hits.append(self.path)
        super().do_POST()


class API(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"data":[{"id":"gpt-4.1","object":"model"}],"models":[]}')

    def do_POST(self):
        j = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        hits = self.server.hits
        seen = self.server.seen
        raw = json.dumps(j.get("tools", []))
        names = re.findall(r'"name": "([^"]*fleet_status)"', raw)
        call = bool(names and not hits and len(seen) < 2)
        if call:
            seen.append(names[0])
        name = names[0] if names else ""
        if hits and "standby" in json.dumps(j) and "printing" in json.dumps(j):
            seen.append("both")
        if "/messages" in self.path:
            chunk = (
                {"type": "tool_use", "id": "toolu_0123", "name": name, "input": {}}
                if call
                else {"type": "text", "text": "done"}
            )
            msg = dict(
                id="msg_1",
                type="message",
                role="assistant",
                model=j["model"],
                content=[chunk],
                stop_reason="tool_use" if call else "end_turn",
                stop_sequence=None,
                usage={"input_tokens": 20, "output_tokens": 12},
            )
            events = [
                dict(type="message_start", message={**msg, "content": [], "stop_reason": None}),
                dict(
                    type="content_block_start",
                    index=0,
                    content_block=chunk if call else {"type": "text", "text": ""},
                ),
                dict(
                    type="content_block_delta",
                    index=0,
                    delta={"type": "input_json_delta", "partial_json": "{}"}
                    if call
                    else {"type": "text_delta", "text": "done"},
                ),
                dict(type="content_block_stop", index=0),
                dict(
                    type="message_delta",
                    delta={"stop_reason": msg["stop_reason"], "stop_sequence": None},
                    usage={"output_tokens": 12},
                ),
                dict(type="message_stop"),
            ]
            data = (
                "".join("event: " + e["type"] + "\ndata: " + json.dumps(e) + "\n\n" for e in events)
                if j.get("stream")
                else json.dumps(msg)
            )
        elif "generatecontent" in self.path.lower():
            part = {"functionCall": {"name": name, "args": {}}} if call else {"text": "done"}
            msg = {
                "candidates": [
                    {"content": {"role": "model", "parts": [part]}, "finishReason": "STOP", "index": 0}
                ],
                "usageMetadata": {
                    "promptTokenCount": 20,
                    "candidatesTokenCount": 12,
                    "totalTokenCount": 32,
                },
            }
            data = (
                ("data: " + json.dumps(msg) + "\n\n") if "stream" in self.path.lower() else json.dumps(msg)
            )
        else:
            a = (
                {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        dict(
                            index=0,
                            id="call_1",
                            type="function",
                            function={"name": name, "arguments": "{}"},
                        )
                    ],
                }
                if call
                else {"role": "assistant", "content": "done"}
            )
            msg = dict(
                id="chatcmpl-1",
                created=int(time.time()),
                model="gpt-4.1",
                object="chat.completion.chunk",
                choices=[dict(index=0, delta=a, finish_reason="tool_calls" if call else "stop")],
            )
            data = (
                "data: " + json.dumps(msg) + "\n\ndata: [DONE]\n\n"
                if j.get("stream")
                else json.dumps(
                    dict(
                        msg,
                        choices=[dict(index=0, message=a, finish_reason="tool_calls" if call else "stop")],
                    )
                )
            )
        self.send_response(200)
        self.send_header(
            "Content-Type",
            "text/event-stream" if data.startswith(("data:", "event:")) else "application/json",
        )
        self.end_headers()
        self.wfile.write(data.encode())


def check(args, h, url, api, hits, seen):
    host = args.client
    work = h / "work"
    work.mkdir()
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in "PATH PATHEXT TEMP TMP SYSTEMROOT WINDIR COMSPEC PROGRAMFILES PROGRAMFILES(X86) PROGRAMDATA NUMBER_OF_PROCESSORS PROCESSOR_ARCHITECTURE".split()
    }
    env.update(
        HOME=str(h),
        USERPROFILE=str(h),
        APPDATA=str(h / "roam"),
        LOCALAPPDATA=str(h / "local"),
        CODEX_HOME=str(h / ".codex"),
        COPILOT_HOME=str(h / ".copilot"),
        GEMINI_CLI_HOME=str(h),
        CI="true",
        NO_COLOR="1",
        DO_NOT_TRACK="1",
        NO_PROXY="127.0.0.1,localhost",
        HTTP_PROXY="http://127.0.0.1:1",
        HTTPS_PROXY="http://127.0.0.1:1",
    )
    prof = h / "test.json"
    prof.write_text(json.dumps({n: {"url": url + "/" + n} for n in ("bench", "enclosed")}))
    rt = runtime(prof)
    if args.bundle:
        br = args.bundle.resolve()
        rt = replace(rt, root=br, python=br / "python.exe")
    c = next(t for t in discover(h, env=env) if t.key == host)
    assert c.path.is_relative_to(h)
    assert not configure([c], rt, "register", h / "backup")[1]
    if host == "claude-code":
        cl = args.executable or "claude"
        env.update(
            ANTHROPIC_BASE_URL=api,
            ANTHROPIC_API_KEY="synthetic",
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            DISABLE_AUTOUPDATER="1",
            ENABLE_TOOL_SEARCH="false",
        )
        cmd = [
            cl,
            "-p",
            prompt,
            "--allowedTools",
            "mcp__klipper_fleet__fleet_status",
            "--max-turns",
            "3",
            "--no-session-persistence",
        ]
        rm = [cl, "mcp", "list"]
    if host == "gemini":
        gm = ["node", args.executable] if args.executable else ["gemini"]
        env.update(
            GEMINI_API_KEY="synthetic",
            GOOGLE_GEMINI_BASE_URL=api,
            GEMINI_TELEMETRY_ENABLED="false",
            GEMINI_CLI_DISABLE_AUTO_UPDATE="true",
        )
        j = json.loads(c.path.read_text())
        j["security"] = {"auth": {"selectedType": "gemini-api-key"}}
        j["mcpServers"]["klipper_fleet"]["trust"] = True
        c.path.write_text(json.dumps(j))
        (h / ".gemini/trustedFolders.json").write_text(json.dumps({str(work): "TRUST_FOLDER"}))
        rm = [*gm, "mcp", "list"]
        cmd = [*gm, "--skip-trust", "-m", "gemini-2.5-flash", "-p", prompt]
    if host == "copilot":
        cp = args.executable or "copilot"
        env.update(
            COPILOT_OFFLINE="true",
            COPILOT_PROVIDER_BASE_URL=api + "/v1",
            COPILOT_PROVIDER_TYPE="openai",
            COPILOT_PROVIDER_API_KEY="synthetic",
            COPILOT_MODEL="gpt-4.1",
        )
        cmd = [
            cp,
            "-p",
            prompt,
            "--model",
            "gpt-4.1",
            "--allow-tool",
            "klipper_fleet(fleet_status)",
            "--no-ask-user",
        ]
        rm = [cp, "mcp", "get", "klipper_fleet"]
    if host == "codex":
        cmd = [sys.executable, root / "scripts/codex_smoke.py"]
        rm = ["codex", "mcp", "list"]
    for step, command in enumerate([cmd, rm]):
        if step:
            assert not configure([c], rt, "remove", h / "backup")[1]
        try:
            r = subprocess.run(command, cwd=work, env=env, capture_output=True, timeout=65)
            data = (r.stdout + r.stderr).decode(errors="replace").replace(str(h), "TEMP")
            if not step:
                assert r.returncode == 0 and len(hits) == 2 and ("both" in seen or host == "codex"), host
                assert all(any(p.startswith("/" + n + "/") for p in hits) for n in ("bench", "enclosed"))
                print(host, "native discovery + invocation verified", len(hits), flush=True)
            else:
                clean = ("klipper_fleet" not in data and r.returncode == 0) or (
                    host == "copilot" and "not found" in data
                )
                print(host, "removal", clean, flush=True)
                assert clean
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("Native client timed out") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=["claude-code", "codex", "gemini", "copilot"])
    parser.add_argument(
        "--bundle", type=Path, help="Installed Windows directory. Default to the source checkout."
    )
    parser.add_argument(
        "--executable", help="Absolute native executable or Gemini CLI JavaScript entry point"
    )
    args = parser.parse_args()
    hits, seen = [], []
    with (
        tempfile.TemporaryDirectory() as tmp,
        ThreadingHTTPServer(("127.0.0.1", 0), PR) as printer,
        ThreadingHTTPServer(("127.0.0.1", 0), API) as api,
    ):
        printer.hits = api.hits = hits
        api.seen = seen
        for s in (printer, api):
            threading.Thread(target=s.serve_forever, daemon=True).start()
        try:
            check(
                args,
                Path(tmp),
                f"http://127.0.0.1:{printer.server_port}",
                f"http://127.0.0.1:{api.server_port}",
                hits,
                seen,
            )
        finally:
            api.shutdown()
            printer.shutdown()


if __name__ == "__main__":
    main()
