import asyncio
import configparser
import difflib
import hashlib
import json
import posixpath
import re
import shlex
from datetime import UTC, datetime
from pathlib import PurePosixPath
from urllib.parse import parse_qs, quote, urlencode, urljoin, urlsplit

import httpx

from .transport import LOCAL, Failure, fleet, page, safe


def digest(content):
    return hashlib.sha256(content).hexdigest()


def relative(path):
    if (
        not path
        or path.startswith("/")
        or "\\" in path
        or any(x in ("", ".", "..") for x in path.split("/"))
    ):
        raise ValueError("Expected relative path within a Moonraker root")
    return path


def endpoint(path):
    return "/server/files/" + quote(relative(path))


async def download(p, path):
    return (await p.request(endpoint(path), raw=True, timeout=90)).content


async def upload(p, path, data):
    root, filename = relative(path).split("/", 1)
    folder, base = posixpath.split(filename)
    res = await p.request(
        "/server/files/upload",
        "POST",
        data={"root": root, "path": folder, "checksum": digest(data)},
        files={"file": (base, data, "application/octet-stream")},
        timeout=120,
    )
    p.cache.clear()
    return res


async def listing(p, root="config"):
    return await p.request("/server/files/list", params={"root": root}, timeout=30)


def stamp():
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")


def archive(p):
    return LOCAL / "backups" / p.name


async def backup(p, all_files=False, paths=None):
    folder = archive(p) / stamp()
    folder.mkdir(parents=True)
    captured = {}
    assumed = None
    if paths is None:
        if all_files:
            paths = [r["path"] for r in await listing(p)]
        else:
            tree = await hierarchy(p, capture=captured)
            assumed = tree["entry_assumed_because"]
            if tree["missing"]:
                raise Failure(f"Unresolved includes: {tree['missing']}")
            paths = tree["files"]
    entries = {}
    sem = asyncio.Semaphore(3)

    async def store(path):
        async with sem:
            data = captured[path] if path in captured else await download(p, "config/" + relative(path))
            key = digest(data)
            (folder / key).write_bytes(data)
            entries[path] = key

    outcomes = await asyncio.gather(*(store(x) for x in paths), return_exceptions=True)
    failures = {k: safe(v) for k, v in zip(paths, outcomes, strict=False) if isinstance(v, Exception)}
    (folder / "index.json").write_text(json.dumps(entries, indent=2))
    (folder / "status.json").write_text(json.dumps({"failed": sorted(failures), "count": len(entries)}))
    return dict(
        backup_id=folder.name,
        count=len(entries),
        failed=failures,
        entry_assumed_because=assumed,
        complete=bool(entries) and not failures and not assumed,
    )


async def save_config(p, path, data, expected=None):
    with p.edit():
        return await _save(p, path, data, expected)


async def _save(p, path, data, expected):
    path = relative(path)
    exists = path in [r["path"] for r in await listing(p)]
    prior = None
    if exists:
        prior = await backup(p, paths=[path])
        if not prior["complete"]:
            raise Failure("Could not capture original")
        original = (archive(p) / prior["backup_id"] / "index.json").read_text()
        old = json.loads(original)[path]
    else:
        old = None
    if expected and expected != (old or "missing"):
        raise Failure("File changed since inspection")
    if exists and digest(await download(p, "config/" + path)) != old:
        raise Failure("Concurrent edit after backup")
    if digest(data) == old:
        return dict(changed=False, sha256=old)
    if not exists and path in [r["path"] for r in await listing(p)]:
        raise Failure("Concurrent create after inspection")
    try:
        result = await upload(p, "config/" + path, data)
        actual = digest(await download(p, "config/" + path))
    except Exception as exc:
        raise Failure(f"Check disk before retry. Original: {prior}. {safe(exc)}") from None
    return dict(
        changed=True,
        original=prior,
        upload=result,
        sha256=actual,
        verified=actual == digest(data),
        loaded="not checked, no restart issued",
    )


async def restore(p, backup_id, paths=None):
    with p.edit():
        return await _restore(p, backup_id, paths)


async def _restore(p, backup_id, paths):
    if not re.fullmatch(r"[0-9]{8}T[0-9]{12}Z", backup_id):
        raise ValueError("Invalid backup ID")
    folder = archive(p) / relative(backup_id)
    index = json.loads((folder / "index.json").read_text())
    selected = paths or list(index)
    status_file = folder / "status.json"
    incomplete = json.loads(status_file.read_text())["failed"] if status_file.exists() else []

    def read(path):
        key = index[relative(path)]
        if not re.fullmatch("[0-9a-f]{64}", key):
            raise Failure("Bad backup index")
        data = (folder / key).read_bytes()
        if digest(data) != key:
            raise Failure(f"Backup hash mismatch for {path}")
        return data

    for path in selected:
        read(path)
    out = {}
    for path in selected:
        try:
            out[path] = await _save(p, path, read(path), None)
            if not out[path].get("verified", True):
                break
        except Exception as exc:
            out[path] = {"error": safe(exc)}
            break
    return {
        "files": out,
        "remaining": sorted(set(selected) - out.keys()),
        "missing_from_capture": incomplete,
        "complete": bool(selected)
        and (bool(paths) or not incomplete)
        and len(out) == len(selected)
        and all("error" not in r and r.get("verified", True) for r in out.values()),
    }


def diff(a, b, left, right, offset, limit):
    return page(
        list(
            difflib.unified_diff(a.splitlines(), b.splitlines(), fromfile=left, tofile=right, lineterm="")
        ),
        offset,
        limit,
    )


async def hierarchy(p, start=None, proposed=None, capture=None):
    files, roots = await asyncio.gather(listing(p), p.request("/server/files/roots"))
    root = next(v["path"] for v in roots if v["name"] == "config")
    fallback = None
    if not start:
        try:
            info = await p.request("/printer/info")
            start = posixpath.relpath(info["config_file"], root)
        except (Failure, KeyError) as e:
            fallback = safe(e)
            start = p.profile.get("config_entry", "printer.cfg")
    names = {r["path"]: r for r in files}
    graph, sections, missing, issues, seen, options = {}, {}, [], [], {}, {}
    empty_globs = []

    async def visit(path, ancestors):
        if path in ancestors:
            issues.append(f"Include cycle {path}")
            return
        if path not in names and path not in (proposed or {}):
            missing.append(path)
            return
        if path not in seen:
            if proposed and path in proposed:
                body = proposed[path]
            elif capture is not None:
                capture[path] = await download(p, "config/" + relative(path))
                body = capture[path].decode("utf-8-sig")
            else:
                meta = names[path]

                async def read():
                    return (await download(p, "config/" + path)).decode("utf-8-sig")

                body = await p.cached(("file", path, meta.get("modified"), meta.get("size")), read, ttl=120)
            seen[path] = body
            parser = configparser.RawConfigParser(strict=False, inline_comment_prefixes=("#", ";"))
            try:
                parser.read_string(body)
            except configparser.Error as e:
                issues.append(f"{path} {type(e).__name__} line {getattr(e, 'lineno', '?')}")
        graph.setdefault(path, [])
        section = None
        for i, line in enumerate(seen[path].splitlines(), 1):
            if m := re.match(r"^\s*\[(.+)\]\s*(?:[#;].*)?$", line):
                section = m[1].strip()
                if section.lower().startswith("include "):
                    spec = posixpath.normpath(
                        posixpath.join(posixpath.dirname(path), section.split(None, 1)[1])
                    )
                    if spec.startswith(root + "/"):
                        spec = posixpath.relpath(spec, root)
                    matches = sorted(
                        f
                        for f in names.keys() | (proposed or {}).keys()
                        if PurePosixPath("/" + f).match("/" + spec)
                    )
                    if not matches:
                        (empty_globs if any(x in spec for x in "*?[") else missing).append(spec)
                    graph[path] += matches
                    for child in matches:
                        await visit(child, ancestors + [path])
                    section = None
                else:
                    sections.setdefault(section, []).append(f"{path}:{i}")
            elif section and (m := re.match(r"^([-\w.]+)\s*[:=]", line)):
                opt = section + "." + m[1].lower()
                if opt in options:
                    issues.append(f"Repeated option {opt} at {options[opt]} and {path}:{i}")
                options[opt] = f"{path}:{i}"

    await visit(start, [])
    return {
        "root": start,
        "entry_assumed_because": fallback,
        "files": list(seen),
        "includes": graph,
        "locations": sections,
        "missing": missing,
        "empty_globs": empty_globs,
        "review": issues,
        "scope": "Static syntax and include check. Wildcards may be optional. Overrides can be intentional. Loaded warnings are independent.",
    }


async def history(p, path, limit):
    if not p.profile.get("history"):
        return {"available": False}
    target = p.profile["history"] + "/" + (relative(path) if path else "")
    host = await fleet.get(p.profile["history_host"]) if p.profile.get("history_host") else p
    raw = p.profile.get("history_repo", ".")
    repo = '"$HOME"/' + shlex.quote(raw[2:]) if raw.startswith("~/") else shlex.quote(raw)
    return await host.ssh(
        f"git -C {repo} log --format='%h %cI %s' -n " + str(int(limit)) + " -- " + shlex.quote(target)
    )


async def camera(p, name):
    def select(views):
        return next((c for c in views if c["name"] == name or (not name and c.get("enabled", True))), None)

    # Local sources already have priority. A registry outage must not mask them.
    local = p.profile.get("cameras", [])
    cam = select(local)
    if cam is None:
        remote = (await p.request("/server/webcams/list"))["webcams"]
        cam = select(remote)
        if cam is None:
            raise Failure("Available cameras: " + str([c["name"] for c in local + remote]))
    url = cam.get("snapshot_url")
    if not url:
        raise Failure("No snapshot URL configured")
    base = p.profile.get("web_ui", urlsplit(p.url).scheme + "://" + urlsplit(p.url).hostname)
    url = urljoin(base + "/", url)
    u = urlsplit(url)
    if u.path.endswith("/webrtc.html") and "src" in parse_qs(u.query):
        url = u._replace(
            path="/api/frame.jpeg", query=urlencode({"src": parse_qs(u.query)["src"][0]})
        ).geturl()
    try:
        async with p.connection() as client:
            r = await client.get(url, timeout=12)
    except httpx.HTTPError as e:
        raise Failure(f"Snapshot failed: {type(e).__name__}") from None
    if not r.is_success or not r.headers.get("content-type", "").startswith("image/"):
        raise Failure(f"Camera did not return an image ({r.status_code})")
    if not r.content:
        raise Failure("Camera returned an empty image")
    return r.content, r.headers["content-type"].split(";")[0]
