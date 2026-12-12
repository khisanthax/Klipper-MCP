"""Derive interface identifiers and argument names from checked-out upstream sources."""

import ast
import json
import os
import re
from pathlib import Path
from urllib.parse import parse_qsl

root = Path(os.environ["KLIPPER_RESEARCH"])
docs = Path(__file__).resolve().parents[1] / "docs"


def write(name, rows):
    print(name, len(rows))
    (docs / name).write_text(json.dumps(rows, sort_keys=True, indent=2) + "\n", encoding="utf8")


def klipper():
    rows = {}
    doc = (root / "klipper/docs/G-Codes.md").read_text(encoding="utf8")
    for line in doc.split("## ", 2)[1].splitlines():
        if not line.startswith("- "):
            continue
        for cmd, rest in re.findall(r"\x60([GMT]\d+)(.*?)\x60", line):
            row = rows.setdefault(cmd, dict(source="documented", module="standard", names=[]))
            row["names"] = sorted(set(row["names"] + re.findall(r"\b([A-Z])(?=<)", rest)))
    for alias, canonical in (("G0", "G1"), ("M84", "M18")):
        if canonical in rows:
            rows[alias] = rows[canonical]
    for block in re.split(r"^### \[", doc, flags=re.MULTILINE)[1:]:
        module = block.partition("]")[0]
        for cmd, rest in re.findall(
            r"^#### ([A-Z0-9_]+)\s*\n(.*?)(?=^#### |\Z)", block, re.DOTALL | re.MULTILINE
        ):
            names = set()
            for syntax in re.findall(r"\x60" + cmd + r"\b([^\x60]*)\x60", rest):
                names.update(re.findall(r"([A-Z][A-Z_0-9]*)=", syntax))
            rows[cmd] = dict(source="documented", module=module, names=sorted(names))
    for source in sorted((root / "klipper/klippy").rglob("*.py")):
        tree = ast.parse(source.read_bytes())
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef) or not node.name.startswith("cmd_"):
                continue
            cmd = node.name[4:]
            if not cmd.isupper():
                continue
            fields = {}
            for call in ast.walk(node):
                if (
                    not isinstance(call, ast.Call)
                    or not isinstance(call.func, ast.Attribute)
                    or not call.func.attr.startswith("get")
                ):
                    continue
                if getattr(call.func.value, "id", "") != "gcmd" or not call.args:
                    continue
                key = getattr(call.args[0], "value", None)
                if isinstance(key, str) and key.isupper():
                    fields[key] = "required or dynamic"
                    if len(call.args) > 1:
                        # Retain scalar facts only. Never export upstream source expressions.
                        value = call.args[1]
                        fields[key] = (
                            value.value
                            if isinstance(value, ast.Constant)
                            and isinstance(value.value, (int, float, bool, type(None)))
                            else "expression"
                        )
            row = rows.setdefault(cmd, dict(source="source inspection", module=source.stem, names=[]))
            if fields:
                row.setdefault("inferred_defaults", {}).update(fields)
    write("klipper.json", rows)


def moonraker():
    rows = {}
    path = root / "moonraker"
    for file in sorted((path / "docs/external_api").glob("*.md")):
        if file.stem == "introduction":
            continue
        for block in re.split(r"^#{2,4} ", file.read_text(encoding="utf8"), flags=re.MULTILINE):
            routes = sorted(
                set(re.findall(r"^(?:GET|POST|DELETE|PATCH|PUT) /[^\s?\x60]*", block, re.MULTILINE))
            )
            methods = set(re.findall(r'"jsonrpc"\s*:\s*"2.0",\s*"method":\s*"([\w.]+)"', block))
            if not routes and not methods:
                continue
            args = set()
            for chunk in re.findall(r"/// api-parameters(.*?)///", block, re.DOTALL):
                args.update(re.findall(r"^\|\s*\x60([^\x60]+)\x60", chunk, re.MULTILINE))
            for query in re.findall(r"^(?:GET|POST|DELETE) /[^\s?]+\?(\S+)", block, re.MULTILINE):
                args.update(
                    k
                    for k, v in parse_qsl(query, keep_blank_values=True)
                    if k not in ("dev_one", "dev_two", "strip1", "strip2")
                )
            if not args:
                for chunk in re.findall(r'"params":\s*{(.*?)}', block, re.DOTALL):
                    args.update(re.findall(r'"(\w+)"\s*:', chunk))
            returns = set()
            for chunk in re.findall(r"/// api-response-spec(.*?)///", block, re.DOTALL):
                returns.update(re.findall(r"^\|\s*\x60([^\x60]+)\x60", chunk, re.MULTILINE))
            methods.difference_update({"firemon_alert_heated", "monitor_alert_heated"})
            for key in methods or routes:
                rows[key] = dict(
                    group=file.stem,
                    http=routes,
                    parameters=sorted(args),
                    returns=sorted(returns) or "native result",
                    tool="file_manager" if not methods and "files/" in key else "moonraker",
                    evidence="upstream docs",
                )
    known = {a for row in rows.values() for a in row["http"]}
    for file in sorted((path / "moonraker").rglob("*.py")):
        tree = ast.parse(file.read_bytes())
        for call in ast.walk(tree):
            if (
                not isinstance(call, ast.Call)
                or getattr(call.func, "attr", "") != "register_endpoint"
                or len(call.args) < 2
            ):
                continue
            route = getattr(call.args[0], "value", None)
            if not isinstance(route, str):
                continue
            for verb in re.findall(r"RequestType\.(\w+)", ast.unparse(call.args[1])):
                key = verb + " " + route
                if verb == "all" or route in (
                    "/connection/register_remote_method",
                    "/connection/send_event",
                    "/server/connection/identify",
                    "/server/websocket/id",
                    "/server/files/delete_file",
                ):
                    continue
                if key not in known:
                    rows[key] = dict(
                        group=file.stem,
                        http=[key],
                        parameters="inspect handler",
                        returns="native result",
                        tool="moonraker",
                        evidence="upstream code",
                    )
    for key, row in rows.items():
        if key.startswith("notify_"):
            row.update(
                tool="moonraker (observe WebSocket)",
                parameters="broadcast",
                returns="positional event data",
            )
        if key == "printer.objects.query":
            row.update(parameters=["objects"])
    for key in (
        "GET /machine/timelapse/settings",
        "GET /machine/timelapse/lastframeinfo",
        "POST /machine/timelapse/settings",
        "POST /machine/timelapse/render",
        "POST /machine/timelapse/saveframes",
    ):
        rows[key] = {
            "http": [key],
            "evidence": "optional timelapse interface",
            "group": "timelapse",
            "tool": "moonraker",
            "parameters": "extension dependent",
            "returns": "native result",
        }
    write("moonraker.json", rows)


if __name__ == "__main__":
    klipper()
    moonraker()
