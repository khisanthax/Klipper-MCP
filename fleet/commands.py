"""Bounded command discovery. Only controller evidence advertises commands."""

import json
import re

from .transport import LOCAL, collect, safe


def template(body, names):
    raw = body.get("gcode")
    code = raw if isinstance(raw, str) else ""
    code = re.sub(r"{#.*?#}|(?m:^\s*[;#][^\n]*)", "", code, flags=re.S)
    params = {}
    for m in re.finditer(
        r"""\bparams\s*(?:\.(\w+)(?!\w|\s*\()|\[\s*['"]([^'"]+)['"]\s*\]"""
        r"""|\.get\(\s*['"]([^'"]+)['"]\s*(?:,\s*([^)]*))?\))"""
        r"""(?:\s*\|\s*(?:default|d)\s*\(([^)]*)\))?""",
        code,
        re.I,
    ):
        key = m[1] or m[2] or m[3]
        field = params.setdefault(key, {"source": "inferred from template"})
        if m[4] is not None or m[5] is not None:
            field["default_expression"] = safe(m[4] if m[4] is not None else m[5])
    calls = {w.upper() for w in re.findall(r"^\s*([A-Za-z_]\w*)\b", code, re.M)}
    calls.update(k.upper() for k in re.findall(r"""(?:MACRO\s*=\s*|gcode_macro\s+)([\w]+)""", code, re.I))
    dynamic = bool(
        re.search(
            r"(?im)^[ \t]*{(?!%)|\bMACRO\s*=\s*{|\bparams(?:\s*\[\s*|\.get\(\s*)[^'\s]|\brawparams\b",
            code.replace('"', "'"),
        )
    )
    return dict(
        parameters=params or "unknown",
        calls=sorted(calls & set(names)),
        dynamic_references=dynamic,
        rawparams="rawparams" in code,
        dependencies=sorted(
            {a or b for a, b in re.findall(r"""printer(?:\.([\w]+)|\[['"]([^'"]+)['"]\])""", code)}
        ),
        defaults={k[9:]: v for k, v in body.items() if k.startswith("variable_")},
    )


def normalize(value):
    if isinstance(value, list):
        value = {k: {} for k in value if isinstance(k, str)}
    if not isinstance(value, dict) or "error" in value:
        return {}
    return {k.strip().upper(): v for k, v in value.items() if isinstance(k, str) and k.strip()}


def sub(data, key, field):
    item = data.get(key) if isinstance(data, dict) else None
    return item.get(field) if isinstance(item, dict) else None


async def inventory(p, upstream, now, refresh=False):
    fields = {"configfile": ["config"], "gcode": ["commands"]}
    parts = await collect(
        {
            "objects": p.query(fields),
            "listing": p.objects(refresh=refresh, allow_partial=True),
            "help": p.request("/printer/gcode/help"),
        }
    )
    state = parts["objects"]
    config = sub(state, "configfile", "config")
    commands = sub(state, "gcode", "commands")
    # Some versions reject a batched request containing an unknown object.
    # Only repeat object reads.
    retries = {}
    if not isinstance(config, dict):
        retries["configfile"] = p.query({"configfile": None})
    if not isinstance(commands, (dict, list)):
        retries["gcode"] = p.query({"gcode": None})
    separate = await collect(retries)
    if "configfile" in separate:
        config = sub(separate["configfile"], "configfile", "config")
    if "gcode" in separate:
        commands = sub(separate["gcode"], "gcode", "commands")
    cfg = config if isinstance(config, dict) else {}
    registry = normalize(commands)
    help_map = normalize(parts["help"])
    macros = {}
    for k, v in cfg.items():
        name = re.fullmatch(r"gcode_macro\s+(\S+)", k.strip(), re.I)
        if name and isinstance(v, dict):
            macros[name[1].upper()] = (k, v)
    object_macros = {}
    # Even three populated sources can leave out a runtime-only macro.
    objects = parts["listing"]
    for key in objects if isinstance(objects, list) else []:
        match = re.fullmatch(r"gcode_macro\s+(\S+)", key, re.I) if isinstance(key, str) else None
        if match:
            obj = match[1].upper()
            object_macros[obj] = key
            macros.setdefault(obj, (key, {}))
    loaded = {name for name, (section, _) in macros.items() if section in cfg}
    sources = {}
    for label, raw, data in (
        ("registry", commands, registry),
        ("help", parts["help"], help_map),
        ("config", config, cfg),
    ):
        available = isinstance(raw, (dict, list)) and not (isinstance(raw, dict) and "error" in raw)
        sources[label] = {
            "state": ("available" if data else "empty" if not raw else "invalid")
            if available
            else "unavailable",
            "count": len(data),
        }
    sources["objects"] = {
        "state": ("available" if objects else "empty") if isinstance(objects, list) else "unavailable",
        "count": len(objects) if isinstance(objects, list) else 0,
    }
    if isinstance(objects, list):
        skipped = sum(not isinstance(name, str) for name in objects)
        if skipped:
            sources["objects"].update(state="partial", count=len(objects) - skipped, skipped=skipped)
    handlers = {}
    hints = LOCAL / (p.name + ".handlers.json")
    if hints.exists():
        try:
            handlers = normalize(json.loads(hints.read_text(encoding="utf-8-sig")))
        except (OSError, ValueError):
            sources["installed_hints"] = {"state": "unreadable"}
    rows = {}
    for name in sorted(registry.keys() | help_map.keys() | macros.keys()):
        desc = ""
        signature = None
        for item in (help_map.get(name), registry.get(name)):
            if isinstance(item, dict):
                for key in ("parameters", "params"):
                    if isinstance(item.get(key), (dict, list)) and item[key]:
                        signature = item[key]
                item = item.get("help") or item.get("description")
            if not desc and isinstance(item, str):
                desc = item
        row = rows[name] = {
            "kind": "macro" if name in macros else "command",
            "reported_by": [
                k
                for k, g in (
                    ("registry", registry),
                    ("help", help_map),
                    ("config", loaded),
                    ("object", object_macros),
                )
                if name in g
            ],
            "description": desc,
        }
        if name in macros:
            row["definition_loaded"] = name in loaded
            section, body = macros[name]
            row.update(template(body, macros.keys()), section=section, definition=body.get("gcode", ""))
            origin = "template inference"
        else:
            row["parameters"] = "unknown"
            origin = "unknown"
            for source, hint in (
                ("controller hint", signature),
                ("installed handler inference", handlers.get(name)),
                ("upstream reference", upstream.get(name)),
            ):
                if isinstance(hint, (list, dict)) and hint:
                    row["parameters"] = hint
                    origin = source
                    break
        row["signature_source"] = origin if row["parameters"] != "unknown" else "unknown"
    missing = set(rows) - registry.keys()
    coverage = dict(
        sources=sources,
        separate_reads=sorted(separate),
        outside_registry=len(missing),
        macro_objects_without_definition=len(object_macros.keys() - loaded),
        missing_help=len(set(rows) - help_map.keys()),
        unconfirmed_handlers=len(handlers.keys() - rows.keys()),
        note="Observed names only. Firmware may omit handlers. Arguments and dynamic calls may be incomplete. Use gcode for unlisted commands.",
    )
    return dict(
        as_of=now(),
        registry=bool(registry),
        commands=rows,
        sections=sorted(cfg),
        config=cfg,
        coverage=coverage,
    )
