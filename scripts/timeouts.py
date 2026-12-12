"""Add missing startup/tool timeouts to just this MCP registration."""

import re
import sys
import tomllib
from pathlib import Path


def apply(path):
    original = path.read_bytes()
    text = original.decode("utf-8-sig")
    config = tomllib.loads(text)
    target = config["mcp_servers"]["klipper_fleet"]
    missing = {
        k: v for k, v in {"startup_timeout_sec": 30, "tool_timeout_sec": 1800}.items() if k not in target
    }
    if not missing:
        return
    header = re.search(r"(?m)^\[mcp_servers\.klipper_fleet\][ \t]*\r?\n", text)
    if not header:
        raise ValueError("Missing standard TOML header")
    newline = "\r\n" if "\r\n" in text else "\n"
    updated = (
        text[: header.end()]
        + "".join(f"{k} = {v}{newline}" for k, v in missing.items())
        + text[header.end() :]
    )
    target.update(missing)
    assert tomllib.loads(updated) == config
    if original != path.read_bytes():
        raise ValueError("Configuration changed during installation")
    temp = path.with_suffix(".klipper.tmp")
    temp.write_bytes(updated.encode("utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf8"))
    temp.replace(path)


if __name__ == "__main__":
    apply(Path(sys.argv[1]))
