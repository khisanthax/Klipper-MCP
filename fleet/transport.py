"""One authority per profile. No redirects, ambient proxies or command replays."""

import asyncio
import json
import os
import re
import shlex
import time
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from websockets.asyncio.client import connect

from .locking import Failure, lease

ROOT = Path(__file__).resolve().parent.parent
# Installed runtimes keep user files independent of upgrades and package caches.
DEFAULT_LOCAL = (
    ROOT / "local"
    if (ROOT / "install.py").is_file() and (ROOT / "AGENTS.md").is_file()
    else Path.home() / ".klipper-mcp"
)
LOCAL = Path(os.environ.get("KLIPPER_DATA", DEFAULT_LOCAL)).expanduser()
PROFILES = Path(os.environ.get("KLIPPER_PROFILES", LOCAL / "printers.json"))


def safe(value):
    text = re.sub(r"(?i)(https?://)[^/\s@]+@", r"\1[hidden]@", str(value))
    return re.sub(
        r'(?i)((?:api[_-]?key|password|token|authorization|secret|access_key|passwd)\b["\x27]?\s*[:=]\s*)[^\r\n]+',
        r"\1[hidden]",
        text,
    )


def page(values, offset=0, limit=50):
    if offset < 0 or limit < 1:
        raise ValueError("Use offset >= 0 and limit >= 1")
    return dict(
        items=values[offset : offset + limit],
        total=len(values),
        next_offset=offset + limit if offset + limit < len(values) else None,
    )


async def collect(tasks):
    results = await asyncio.gather(*tasks.values(), return_exceptions=True)
    return {
        k: {"error": safe(v)} if isinstance(v, Exception) else v
        for k, v in zip(tasks, results, strict=False)
    }


class RequestFailure(Failure):
    """Preserve machine-readable context for local connection guidance."""

    def __init__(self, message, *, status=None, reason=None):
        super().__init__(message)
        self.status = status
        self.reason = reason


class MissingCredential(Failure):
    """Never fall back to unauthenticated access for this profile."""


class Printer:
    def __init__(self, name, profile, transport=None):
        self.name, self.profile = name, profile
        self.url = profile["url"].rstrip("/")
        u = urlsplit(self.url)
        if (
            not u.hostname
            or u.scheme not in ("http", "https")
            or u.username is not None
            or u.query
            or u.fragment
        ):
            raise ValueError("Use a Moonraker base URL without credentials or query")
        self.headers = {}
        for key, header, prefix in (
            ("api_key_env", "X-Api-Key", ""),
            ("bearer_env", "Authorization", "Bearer "),
        ):
            if key in profile:
                value = os.getenv(profile[key])
                if not value:
                    raise MissingCredential(
                        f"{name} needs a credential variable. Check the profile and restart the AI client."
                    )
                self.headers[header] = prefix + value
        self.http = httpx.AsyncClient(
            trust_env=False,
            follow_redirects=False,
            transport=transport,
            limits=httpx.Limits(max_connections=8, max_keepalive_connections=6),
        )
        self.cache = {}
        self.lock = asyncio.Lock()
        # A catalog fetch can await the same listing as a concurrent overview.
        # The listing never depends on the catalog or file cache.
        self.object_lock = asyncio.Lock()
        self.requests = 0
        self._active_http = 0
        self._retired = False

    async def retire(self):
        # New lookups already use the replacement. Let any sent request finish
        # on the original pool, including a write awaiting acknowledgement.
        self._retired = True
        if not self._active_http:
            await self.http.aclose()

    def check_current(self):
        if self._retired:
            raise Failure("Profile changed. Request not dispatched. Refresh the printer selection.")

    @asynccontextmanager
    async def connection(self):
        self.check_current()
        self._active_http += 1
        try:
            yield self.http
        finally:
            self._active_http -= 1
            if self._retired and not self._active_http:
                await self.http.aclose()

    def edit(self):
        # HTTPX canonicalizes case and default ports. Ignore trailing slash.
        return lease("files:" + str(httpx.URL(self.url)))

    async def request(
        self, path, method="GET", params=None, body=None, *, raw=False, timeout=10, headers=None, **kwargs
    ):
        if not path.startswith("/") or path.startswith("//"):
            raise ValueError("Supply an endpoint path beginning with /")
        self.requests += 1
        try:
            async with self.connection() as client:
                r = await client.request(
                    method,
                    self.url + path,
                    params=params,
                    json=body,
                    headers={**self.headers, **(headers or {})},
                    timeout=timeout,
                    **kwargs,
                )
        except httpx.HTTPError as e:
            raise RequestFailure(
                f"{self.name} {type(e).__name__} on {method} {path.split('?')[0]}. Outcome unknown if submitted. No retry.",
                reason="timeout" if isinstance(e, httpx.TimeoutException) else "connection",
            ) from None
        if not r.is_success:
            try:
                msg = r.json().get("error", {}).get("message", "")
            except (ValueError, AttributeError):
                msg = ""
            raise RequestFailure(
                f"HTTP {r.status_code} {method} {path.split('?')[0]} {safe(msg)[:450]}",
                status=r.status_code,
            )
        if raw:
            return r
        if r.status_code == 204:
            return None
        try:
            data = r.json()
        except ValueError:
            message = "Expected JSON. Use file transfer for binary data."
            if method.upper() not in ("GET", "HEAD"):
                message += " Outcome unknown if submitted. No retry."
            raise RequestFailure(message, reason="format") from None
        if isinstance(data, dict):
            if data.get("error"):
                raise Failure(safe(data["error"])[:550])
            return data.get("result", data)
        return data

    async def query(self, objects):
        return (await self.request("/printer/objects/query", "POST", body={"objects": objects}))["status"]

    async def cached(self, key, fetch, ttl=60, refresh=False, *, cache_if=None):
        async with self.object_lock if key == "objects" else self.lock:
            if not refresh and key in self.cache and time.monotonic() - self.cache[key][0] < ttl:
                return self.cache[key][1]
            self.cache.pop(key, None)
            data = await fetch()
            if cache_if is not None and not cache_if(data):
                return data
            if len(self.cache) >= 512:
                self.cache.pop(next(iter(self.cache)))
            self.cache[key] = (time.monotonic(), data)
            return data

    async def objects(self, refresh=False, *, allow_partial=False):
        async def fetch():
            result = await self.request("/printer/objects/list")
            names = result.get("objects") if isinstance(result, dict) else None
            if not isinstance(names, list):
                raise Failure("Invalid printer object list")
            return names

        def complete(names):
            if all(isinstance(name, str) for name in names):
                return True
            if allow_partial:
                return False
            raise Failure("Invalid printer object list")

        return await self.cached("objects", fetch, refresh=refresh, cache_if=complete)

    async def rpc(self, method, params=None, timeout=30, watch=0, follow=None):
        """One or two ordered calls on a socket. Observe broadcasts, never infer causality."""
        self.check_current()
        sent = False
        events = []

        async def exchange(ws, ident, name, args):
            nonlocal sent
            self.check_current()
            self.requests += 1
            sent = True
            await ws.send(json.dumps(dict(jsonrpc="2.0", method=name, params=args or {}, id=ident)))
            while True:
                row = json.loads(await ws.recv())
                if type(row.get("id")) is int and row["id"] == ident:
                    if ("result" in row) == ("error" in row):
                        raise Failure("Invalid WebSocket reply, outcome unknown after dispatch. No retry.")
                    if "error" in row:
                        raise Failure(f"{safe(row['error'])[:500]} Events: {safe(events[-5:])[:500]}")
                    return row.get("result")
                if "method" in row:
                    events.append(row)

        try:
            async with asyncio.timeout(timeout + watch):
                async with connect(
                    "ws" + self.url[4:] + "/websocket",
                    additional_headers=self.headers,
                    proxy=None,
                    open_timeout=min(8, timeout),
                    close_timeout=1,
                    max_size=None,
                ) as ws:
                    first = await exchange(ws, 1, method, params)
                    second = await exchange(ws, 2, *follow) if follow else None
                    if watch > 0:
                        try:
                            async with asyncio.timeout(watch):
                                async for msg in ws:
                                    events.append(json.loads(msg))
                            raise Failure("Observation connection closed early")
                        except TimeoutError:
                            pass
                    return {
                        "result": first,
                        **({"followup": second} if follow else {}),
                        "notifications": events,
                    }
        except Failure:
            raise
        except Exception as e:
            outcome = "outcome unknown after dispatch" if sent else "not dispatched"
            raise Failure(f"WebSocket {type(e).__name__}, {outcome}. No retry.") from None

    async def ssh(self, command, timeout=20):
        self.check_current()
        if not self.profile.get("ssh"):
            raise Failure("No SSH route configured")
        args = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5"]
        if via := self.profile.get("via"):
            args += [via, shlex.join(args + [self.profile["ssh"], command])]
        else:
            args += [self.profile["ssh"], command]
        env = os.environ.copy()
        # Windows OpenSSH exits 255 with no stderr if stdio clients omit PROGRAMDATA.
        if os.name == "nt" and not env.get("PROGRAMDATA"):
            env["PROGRAMDATA"] = str(Path(env["SYSTEMROOT"]).anchor + "ProgramData")
        proc = await asyncio.create_subprocess_exec(
            *args, stdout=-1, stderr=-1, stdin=asyncio.subprocess.DEVNULL, env=env
        )
        try:
            out, err = await asyncio.wait_for(proc.communicate(), timeout)
        except (TimeoutError, asyncio.CancelledError) as e:
            proc.kill()
            await proc.wait()
            if isinstance(e, asyncio.CancelledError):
                raise
            raise Failure("SSH timeout. Remote outcome unknown.") from None
        return dict(
            exit_code=proc.returncode,
            stdout=safe(out.decode(errors="replace")),
            stderr=safe(err.decode(errors="replace")),
        )


class Fleet:
    def __init__(self, path=PROFILES):
        self.path = path
        self.clients = {}
        self.errors = {}
        self.version = None

    async def load(self):
        stat = self.path.stat()
        version = (stat.st_mtime_ns, stat.st_ino, stat.st_size)
        if version != self.version:

            def unique(pairs):
                if len(pairs) != len(dict(pairs)):
                    raise Failure("Duplicate printer name or profile field")
                return dict(pairs)

            profiles = json.loads(self.path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
            if not profiles or any(not re.fullmatch(r"[\w-]+", k) for k in profiles):
                raise Failure(
                    "Profiles require unique names made from letters, digits, underscore and dash"
                )
            old = self.clients
            clients, errors = {}, {}
            try:
                for name, row in profiles.items():
                    if name in old and old[name].profile == row:
                        clients[name] = old[name]
                        continue
                    try:
                        clients[name] = Printer(name, row)
                    except MissingCredential as exc:
                        errors[name] = {"error": str(exc)}
            except Exception:
                for name, item in clients.items():
                    if item is not old.get(name):
                        await item.http.aclose()
                raise
            self.clients, self.errors = clients, errors
            self.version = version
            for item in old.values():
                if item not in self.clients.values():
                    await item.retire()
        return self.clients

    async def get(self, name):
        clients = await self.load()
        if name in self.errors:
            raise MissingCredential(self.errors[name]["error"])
        if name not in clients:
            raise Failure(f"Unknown printer. Choose from {list(clients)}")
        return clients[name]

    async def close(self):
        for p in self.clients.values():
            await p.http.aclose()
        self.version = None
        self.clients = {}
        self.errors = {}


fleet = Fleet()
