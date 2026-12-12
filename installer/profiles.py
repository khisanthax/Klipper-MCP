"""Local printer editor model. Credentials stay in environment variables."""

import asyncio
import hashlib
import json
import os
import re
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from fleet.discovery import catalog
from fleet.locking import settings_lock
from fleet.transport import Printer, RequestFailure


class ProfileError(ValueError):
    pass


FIELDS = {
    "url": "Moonraker URL",
    "api_key_env": "API key variable",
    "bearer_env": "Bearer token variable",
    "ssh": "SSH destination",
    "via": "SSH jump host",
    "config_entry": "Config entry file",
}


def validate(name, row):
    if not re.fullmatch(r"[\w-]+", name):
        raise ProfileError("Use a printer name with letters, numbers, dashes or underscores.")
    if not isinstance(row, dict) or any(k in row and not isinstance(row[k], str) for k in FIELDS):
        raise ProfileError("Each printer needs a URL and text fields.")
    try:
        url = row.get("url", "")
        parts = urlsplit(url)
        port = parts.port
        if (
            parts.scheme not in ("http", "https")
            or not parts.hostname
            or port == 0
            or parts.username is not None
            or parts.fragment
            or parts.query
            or re.search(r"[\s\\]", url)
        ):
            raise ValueError
    except ValueError:
        raise ProfileError(
            "Use an http or https Moonraker URL without passwords, queries or spaces."
        ) from None
    for key in ["api_key_env", "bearer_env"]:
        if key in row and not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", row[key]):
            raise ProfileError("Enter the environment variable name. Never paste a secret here.")
    for key in ["ssh", "via"]:
        if key in row and (not row[key] or row[key].startswith("-") or re.search(r"[\s\x00]", row[key])):
            raise ProfileError("Use one SSH alias or user@host per field. Define options in OpenSSH.")
    entry = row.get("config_entry")
    if entry and (
        entry.startswith("/") or "\\" in entry or any(part in ("", ".", "..") for part in entry.split("/"))
    ):
        raise ProfileError("Use a config file path relative to the printer configuration directory.")
    if row.get("via") and not row.get("ssh"):
        raise ProfileError("Specify an SSH destination before a jump host.")


def parse(raw):
    def unique(items):
        if len(items) != len(dict(items)):
            raise ProfileError("Duplicate printer or field in this file.")
        return dict(items)

    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ProfileError("Select a printer profile file.")
    for name, row in data.items():
        validate(name, row)
    return data


def current(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


class Profiles:
    def __init__(self, path, backups=None):
        self.path = Path(path).expanduser().resolve()
        self.backups = backups or Path.home() / ".klipper-mcp" / "profile-backups"
        self.raw = current(self.path)
        self.rows = parse(self.raw) if self.raw is not None else {}

    def change(self, original, name=None, row=None):
        rows = dict(self.rows)
        if original is not None:
            if original not in rows:
                raise ProfileError("Reload the selected printer first.")
            del rows[original]
        if name is not None:
            validate(name, row)
            if name in rows:
                raise ProfileError("That name is already in use.")
            rows[name] = row
        if original != name:
            for other_name, other in rows.items():
                if original and other.get("history_host") == original:
                    if not name:
                        raise ProfileError("Another printer uses this history host. Update it first.")
                    rows[other_name] = dict(other, history_host=name)
        if rows == self.rows:
            return
        raw = (json.dumps(rows, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
        with settings_lock(self.path):
            self._replace(raw)
        self.rows, self.raw = rows, raw

    def _replace(self, raw):
        def compare():
            if current(self.path) != self.raw:
                raise ProfileError("Profiles changed in another window. Reload before saving.")

        compare()
        if self.raw is not None:
            self.backups.mkdir(parents=True, mode=0o700, exist_ok=True)
            filename = (
                datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ-")
                + hashlib.sha256(self.raw).hexdigest()[:12]
                + ".bak"
            )
            with os.fdopen(
                os.open(self.backups / filename, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb"
            ) as f:
                f.write(self.raw)
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        temp = tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False)
        try:
            with temp:
                temp.write(raw)
                temp.flush()
                os.fsync(temp.fileno())
            compare()
            os.replace(temp.name, self.path)
        finally:
            Path(temp.name).unlink(missing_ok=True)


def connection_hint(exc):
    # Never show the server response, credentials or address in a dialog.
    if exc.reason == "timeout":
        return "Moonraker timed out. Check the network and that the printer host is running."
    if exc.reason == "connection":
        return "Cannot connect. Check the printer address, port, network and HTTPS settings."
    if exc.status == 401:
        return "Moonraker requires authentication (401). Check the variable name and restart the manager after setting it."
    if exc.status == 403:
        return "Access denied (403). Check Moonraker permissions and the configured credential."
    if exc.status in (502, 503, 504):
        return f"Service unavailable ({exc.status}). Check Moonraker and any web proxy."
    if exc.status is not None and 300 <= exc.status < 400:
        return "The address redirected. Use the final Moonraker base URL, including http or https."
    if exc.status is not None and exc.status != 404:
        return f"Moonraker request returned HTTP {exc.status}. Check the server status."
    return "Check the Moonraker address and port. A web interface page cannot provide server information."


async def probe(name, row, transport=None, ssh=False):
    validate(name, row)
    for k in ("api_key_env", "bearer_env"):
        if row.get(k) and not os.environ.get(row[k]):
            raise ProfileError("A credential variable is missing. Set it and reopen the manager.")
    p = Printer(name, row, transport)
    try:
        if ssh:
            if not row.get("ssh"):
                raise ProfileError("Set an SSH destination first.")
            result = await p.ssh("true", timeout=10)
            if result["exit_code"]:
                raise ProfileError("SSH test failed. Check your OpenSSH alias and key.")
            return "SSH responded to the read-only check."
        async with asyncio.timeout(24):
            info = await p.request("/server/info")
            if not isinstance(info, dict) or not any(
                k in info for k in ("moonraker_version", "klippy_state", "components")
            ):
                raise ProfileError("The URL responded without Moonraker server information.")
            cat = await catalog(p, True)
            try:
                objects = await p.objects(True)
            except Exception:
                objects = None
            kinds = [
                label
                for obj, label in (("mmu", "Happy Hare"), ("AFC", "AFC"), ("toolchanger", "Tool changer"))
                if obj in (objects or [])
            ]
            macros = sum(v["kind"] == "macro" for v in cat["commands"].values())
            missing = [k for k, v in cat["coverage"]["sources"].items() if v["state"] != "available"]
            state = info.get("klippy_state")
            label = (
                state if state in ("ready", "startup", "error", "shutdown", "disconnected") else "unknown"
            )
            return (
                f"Moonraker connected  ·  Klipper {label}\n"
                f"{len(cat['commands'])} commands  ·  {macros} macro{'s' if macros != 1 else ''}  ·  "
                + (f"{len(objects)} objects" if objects is not None else "object list unavailable")
                + ("  ·  " + ", ".join(kinds) if kinds else "")
                + ("\nIncomplete sources — " + ", ".join(missing) if missing else "")
            )
    except RequestFailure as exc:
        raise ProfileError(connection_hint(exc)) from None
    except TimeoutError:
        raise ProfileError("The connection test timed out. Check the printer host and network.") from None
    finally:
        await p.http.aclose()
