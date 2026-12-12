"""Surgical JSON/JSONC edits and round-trip TOML, with validated atomic replacement."""

import copy
import json
import os
import re
import stat
import tempfile
import tomllib
from datetime import UTC, datetime
from pathlib import Path

import tomlkit

NAME = "klipper_fleet"


class Conflict(ValueError):
    """Invalid input or a registration owned by something else."""


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise Conflict("Duplicate settings key. Resolve duplicates in the client first.")
    return data


# Mask comments and trailing commas without changing source positions. Strings are opaque.
TOKENS = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*.*?\*/', re.S)


def clean(text):
    source = TOKENS.sub(lambda m: m[0] if m[0].startswith('"') else " " * len(m[0]), text)
    return re.sub(r'"(?:\\.|[^"\\])*"|,(?=\s*[}\]])', lambda m: " " if m[0] == "," else m[0], source)


def decode(text, kind):
    if not text.strip():
        return {}
    try:
        data = tomllib.loads(text) if kind == "toml" else json.loads(clean(text), object_pairs_hook=unique)
    except (ValueError, TypeError) as e:
        raise Conflict("Invalid or ambiguous settings. Original file left unchanged.") from e
    if not isinstance(data, dict):
        raise Conflict("Expected an object at the top of the settings file.")
    return data


def object_members(text, start):
    """Collect key, key start, value start, value end for the immediate members."""
    decoder = json.JSONDecoder()

    def skip(pos):
        while pos < len(text) and text[pos].isspace():
            pos += 1
        return pos

    i = skip(start)
    if text[i] != "{":
        raise Conflict("Expected a server settings object.")
    left = i
    items = {}
    i = skip(i + 1)
    while text[i] != "}":
        key, end = decoder.raw_decode(text, i)
        value = skip(skip(end) + 1)
        _, last = decoder.raw_decode(text, value)
        items[key] = (i, value, last)
        i = skip(last)
        if text[i] == ",":
            i = skip(i + 1)
    return left, items


def remove_member(text, positions):
    i, _, k = positions
    # Remove the adjacent delimiter, even if it was a JSONC trailing comma.
    tokens = TOKENS.sub(lambda m: " " * len(m[0]) if m[0].startswith("/") else m[0], text)
    after = re.match(r"\s*,", tokens[k:])
    if after:
        comma = k + after.end() - 1
        return text[:i] + text[k:comma] + text[comma + 1 :]
    before = tokens[:i].rstrip()
    if before.endswith(","):
        comma = len(before) - 1
        return text[:comma] + text[comma + 1 : i] + text[k:]
    return text[:i] + text[k:]


def update_object(text, value):
    """Keep comments and formatting inside a managed JSONC entry."""
    for key in set(json.loads(clean(text))) - value.keys():
        # Only installer-managed environment keys are ever removed on update.
        if key != "KLIPPER_DATA":
            raise Conflict("Unexpected field removal.")
        _, fields = object_members(clean(text), 0)
        text = remove_member(text, fields[key])
    for key, wanted in value.items():
        source = clean(text)
        left, fields = object_members(source, 0)
        if key in fields:
            _, start, end = fields[key]
            current = json.loads(source[start:end])
            if current == wanted:
                continue
            replacement = (
                update_object(text[start:end], wanted)
                if isinstance(wanted, dict) and isinstance(current, dict)
                else json.dumps(wanted, ensure_ascii=False)
            )
            text = text[:start] + replacement + text[end:]
        else:
            addition = json.dumps(key) + ": " + json.dumps(wanted, ensure_ascii=False)
            text = text[: left + 1] + addition + (", " if fields else "") + text[left + 1 :]
    return text


def json_edit(text, table, value):
    if not text.strip():
        text = "{}\n"
    source = clean(text)
    left, root = object_members(source, 0)
    key = NAME
    if table not in root:
        key = table
        value = {NAME: value}
        fields = root
    else:
        left, fields = object_members(source, root[table][1])
    nl = "\r\n" if "\r\n" in text else "\n"
    if key in fields:
        i, j, k = fields[key]
        if value is None:
            return remove_member(text, fields[key])
        if json.loads(source[j:k]) == value:
            return text
        return text[:j] + update_object(text[j:k], value) + text[k:]
    indent = "  " if key == table else "    "
    payload = json.dumps(value, indent=2, ensure_ascii=False).replace("\n", nl + indent)
    addition = nl + indent + json.dumps(key) + ": " + payload + ("," if fields else nl + indent[:-2])
    return text[: left + 1] + addition + text[left + 1 :]


def managed(entry, script):
    if not isinstance(entry, dict) or entry.get("url"):
        return False
    args = entry.get("args")
    if not isinstance(args, list) or len(args) != 2 or args[0] != "-B" or not isinstance(args[1], str):
        return False
    old = Path(args[1])
    if old.name != "server.py":
        return False
    if old == script:
        return True
    if str(old).startswith(("//", chr(92) * 2)):
        return False
    project = old.parent / "pyproject.toml"
    if not old.is_absolute() or not project.is_file():
        return False
    metadata = tomllib.loads(project.read_text(encoding="utf8"))
    return (
        metadata.get("project", {}).get("name") == "klipper-fleet-mcp"
        and (old.parent / "fleet" / "transport.py").is_file()
        and (old.parent / "fleet" / "discovery.py").is_file()
    )


def render(text, client, runtime, operation):
    data = decode(text, client.kind)
    table = client.table
    if not isinstance(data.get(table, {}), dict):
        raise Conflict("Client server table is not an object.")
    servers = data.get(table, {})
    current = servers.get(NAME)
    if NAME in servers and not managed(current, runtime.script):
        raise Conflict("Name already belongs to a different or unrecognized registration.")
    if operation == "remove" and NAME not in servers:
        return text
    if current is not None and not isinstance(current.get("env", {}), dict):
        raise Conflict("Expected an environment mapping.")
    migrated = (runtime.profiles.parent / ".klipper-migrated").is_file()
    if operation == "register" and current is not None:
        if (
            (not migrated or current.get("env", {}).get("KLIPPER_DATA") == str(runtime.profiles.parent))
            and current.get("command") == str(runtime.python)
            and current.get("args") == ["-B", str(runtime.script)]
            and current.get("env", {}).get(
                "KLIPPER_PROFILES", str(runtime.root / "local" / "printers.json")
            )
            == str(runtime.profiles)
        ):
            return text
        raise Conflict("Already registered. Choose Update for a different installation or profile file.")
    if operation == "update" and current is None:
        raise Conflict("No registration. Choose Register first.")
    if operation not in ("remove", "register", "update"):
        raise ValueError("Invalid operation")
    expected = copy.deepcopy(data)
    target = expected.setdefault(table, {})
    if operation == "remove":
        del target[NAME]
        entry = None
    else:
        entry = target.setdefault(NAME, {})
        entry.update(command=str(runtime.python), args=["-B", str(runtime.script)])
        if not isinstance(entry.get("env", {}), dict):
            raise Conflict("Expected an environment mapping.")
        env = entry.setdefault("env", {})
        previous = env.get("KLIPPER_DATA")
        if migrated:
            env["KLIPPER_DATA"] = str(runtime.profiles.parent)
        elif (
            isinstance(previous, str)
            and env.get("KLIPPER_PROFILES") == str(Path(previous) / "printers.json")
            and (Path(previous) / ".klipper-migrated").is_file()
        ):
            del env["KLIPPER_DATA"]
        env["KLIPPER_PROFILES"] = str(runtime.profiles)
        for key, val in client.defaults.items():
            entry.setdefault(key, val)
    if data == expected:
        return text
    if client.kind == "toml":
        doc = tomlkit.parse(text)
        if table not in doc:
            doc[table] = tomlkit.table()
        if entry is None:
            implicit_parent = isinstance(doc[table], tomlkit.items.Table) and doc[table].is_super_table()
            del doc[table][NAME]
        elif current is None:
            doc[table][NAME] = entry
        else:
            section = doc[table][NAME]
            for k, v in entry.items():
                if k == "env" and k in section:
                    for key in ("KLIPPER_PROFILES", "KLIPPER_DATA"):
                        if key in v:
                            section[k][key] = v[key]
                        elif key in section[k]:
                            del section[k][key]
                elif section.get(k) != v:
                    section[k] = v
        changed = tomlkit.dumps(doc)
        # An implicit parent vanishes with its last child in TOML. An explicit
        # parent and any neighboring servers must still survive validation.
        if entry is None and implicit_parent and not target and table not in tomllib.loads(changed):
            del expected[table]
    else:
        changed = json_edit(text, table, entry)
    if decode(changed, client.kind) != expected:
        raise Conflict("Settings verification failed. Original file left unchanged.")
    return changed


def apply(client, runtime, operation, backup_dir=None):
    from fleet.locking import settings_lock

    with settings_lock(client.path):
        return _apply(client, runtime, operation, backup_dir)


def _apply(client, runtime, operation, backup_dir):
    path = client.path.expanduser().resolve()
    old = path.read_bytes() if path.exists() else None
    text = (old or b"").decode("utf-8-sig")
    updated = render(text, client, runtime, operation)
    if text == updated:
        return "unchanged"
    raw = updated.encode("utf-8-sig" if old and old.startswith(b"\xef\xbb\xbf") else "utf8")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if old is not None:
        folder = backup_dir or Path.home() / ".klipper-mcp" / "client-backups"
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        name = client.key + "-" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ") + ".bak"
        with os.fdopen(os.open(folder / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
            f.write(old)
    handle = tempfile.NamedTemporaryFile(mode="wb", delete=False, dir=path.parent)
    tmp = Path(handle.name)
    try:
        with handle:
            handle.write(raw)
        if (path.read_bytes() if path.exists() else None) != old:
            raise Conflict("Client changed settings. Refresh and try again.")
        if old is not None:
            tmp.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return {"register": "registered", "update": "updated", "remove": "removed"}[operation]
