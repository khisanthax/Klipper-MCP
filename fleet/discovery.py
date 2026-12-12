import json
import re
from datetime import UTC, datetime

from .transport import LOCAL, ROOT, collect, safe


def now():
    return datetime.now(UTC).isoformat()


def references(file):
    path = ROOT / "docs" / file
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else {}


def macro_info(body, names):
    code = body.get("gcode", "")
    params = {}
    for m in re.finditer(
        r"""params(?:\.([\w]+)|\[['"]([^'"]+)['"]\])(?:\s*\|\s*(?:default|d)\(([^)]*)\))?""",
        code,
        re.IGNORECASE,
    ):
        key = m[1] or m[2]
        params.setdefault(key, {"source": "inferred from template"})
        if m[3] is not None:
            params[key]["default_expression"] = safe(m[3])
    calls = {w.upper() for w in re.findall(r"^\s*([A-Za-z_]\w*)\b", code, re.MULTILINE)}
    calls.update(
        k.upper() for k in re.findall(r"""(?:MACRO=|gcode_macro\s+)([\w]+)""", code, re.IGNORECASE)
    )
    return dict(
        parameters=params or "unknown",
        calls=sorted(calls & names),
        rawparams="rawparams" in code,
        dependencies=sorted(
            {a or b for a, b in re.findall(r"""printer(?:\.([\w]+)|\[['"]([^'"]+)['"]\])""", code)}
        ),
        defaults={k[9:]: v for k, v in body.items() if k.startswith("variable_")},
    )


async def catalog(p, refresh=False):
    async def fetch():
        parts = await collect(
            {
                "objects": p.query({"configfile": ["config"], "gcode": ["commands"]}),
                "help": p.request("/printer/gcode/help"),
            }
        )
        s, h = parts["objects"], parts["help"]
        if "error" in s:
            raise RuntimeError(s["error"])
        if "error" in h:
            h = {}
        cfg = s["configfile"]["config"]
        macros = {
            k.split(None, 1)[1].upper(): (k, v)
            for k, v in cfg.items()
            if k.lower().startswith("gcode_macro ")
        }
        registered = s.get("gcode", {}).get("commands") or {}
        docs = references("klipper.json")
        handlers = LOCAL / (p.name + ".handlers.json")
        if handlers.exists():
            docs.update(json.loads(handlers.read_text()))
        rows = {}
        for name in sorted(set(registered) | set(h) | set(macros)):
            entry = registered.get(name) or {}
            row = {
                "kind": "macro" if name in macros else "command",
                "reported_by": [
                    k
                    for k, group in [("registry", registered), ("help", h), ("config", macros)]
                    if name in group
                ],
                "description": h.get(name) or entry.get("help") or "",
            }
            if name in macros:
                section, body = macros[name]
                row.update(
                    macro_info(body, macros.keys()), section=section, definition=body.get("gcode", "")
                )
            else:
                row["parameters"] = docs.get(name, "unknown")
            rows[name] = row
        return dict(as_of=now(), registry=bool(registered), commands=rows, sections=sorted(cfg), config=cfg)

    return await p.cached("catalog", fetch, refresh=refresh)


async def trace(p, name, refresh=False):
    cat = await catalog(p, refresh)
    rows = cat["commands"]
    name = name.upper()
    if name not in rows and not refresh:
        return await trace(p, name, True)
    entry = rows.get(name)
    if not entry:
        return {"advertised": False, "upstream": references("klipper.json").get(name), "execution": "gcode"}
    graph = {}
    stack = [name]
    while stack:
        n = stack.pop()
        if n in graph:
            continue
        graph[n] = rows[n].get("calls", [])
        stack += graph[n]
    data = dict(
        name=name,
        as_of=cat["as_of"],
        **entry,
        graph=graph,
        callers=[k for k, v in rows.items() if name in v.get("calls", [])],
        note="Literal references only. Inspect templates for dynamic calls.",
    )
    if "section" in entry:
        data["runtime"] = await p.query({entry["section"]: None})
    return data


async def status(p, detail=False):
    fields = {
        "webhooks": ["state", "state_message"],
        "print_stats": ["state", "filename", "print_duration", "message", "info"],
        "virtual_sdcard": ["progress"],
        "extruder": ["temperature", "target"],
        "heater_bed": ["temperature", "target"],
        "display_status": ["message", "progress"],
        "exclude_object": ["current_object"],
    }
    if detail:
        fields.update(
            dict.fromkeys(
                [
                    "toolhead",
                    "fan",
                    "gcode_move",
                    "motion_report",
                    "idle_timeout",
                    "system_stats",
                    "input_shaper",
                    "probe",
                    "quad_gantry_level",
                    "z_tilt",
                    "heaters",
                    "extruder",
                ]
            )
        )
    try:
        s = await p.query(fields)
    except Exception as e:
        server = await p.request("/server/info")
        return {
            "moonraker": server.get("moonraker_version"),
            "klipper": server.get("klippy_state"),
            "query_error": safe(e),
        }
    state = s.get("webhooks", {}).get("state")
    if state != "ready":
        p.cache.clear()
    stats = s.get("print_stats", {})
    d = s.get("display_status", {}).get("progress") or s.get("virtual_sdcard", {}).get("progress")
    out = {
        "klipper": state,
        "job": stats.get("state"),
        "progress": d,
        "file": stats.get("filename"),
        "layers": stats.get("info"),
        "object": s.get("exclude_object", {}).get("current_object"),
        "messages": [
            m
            for m in (
                stats.get("message"),
                s.get("display_status", {}).get("message"),
                s.get("webhooks", {}).get("state_message") if state != "ready" else "",
            )
            if m
        ],
        "hotend": s.get("extruder", {}),
        "bed": s.get("heater_bed", {}),
    }
    if d and 0 < d <= 1 and stats.get("state") == "printing" and stats.get("print_duration"):
        out["linear_eta_seconds"] = round(stats["print_duration"] * (1 - d) / d)
    if detail:
        out["objects"] = s
        out.update(
            await collect(
                {
                    "server": p.request("/server/info"),
                    "printer": p.request("/printer/info"),
                    "host": p.request("/machine/proc_stats"),
                }
            )
        )
    return {k: v for k, v in out.items() if v is not None and v != "" and v != []}


def filament(s):
    afc = s.get("AFC", {})
    mmu = s.get("mmu", {})
    lanes = []
    if afc:
        for key, row in s.items():
            if key.lower().startswith("afc_lane "):
                lanes.append(
                    {
                        k: row.get(k)
                        for k in (
                            "name",
                            "prep",
                            "load",
                            "selector",
                            "tool_loaded",
                            "loaded_to_hub",
                            "spool_id",
                            "map",
                            "current_map",
                            "runout_lane",
                            "status",
                            "material",
                            "color",
                        )
                    }
                )
    if mmu:
        for i in range(mmu.get("num_gates") or len(mmu.get("gate_status", []))):
            lane = {"gate": i}
            for key in (
                "gate_status",
                "gate_material",
                "gate_color",
                "gate_spool_id",
                "endless_spool_groups",
            ):
                vals = mmu.get(key) or []
                if i < len(vals):
                    lane[key] = vals[i]
            lanes.append(lane)
    return {
        "controller": "AFC"
        if afc
        else "Happy Hare"
        if mmu
        else "toolchanger"
        if "toolchanger" in s
        else "no recognized controller",
        "lanes": lanes,
        "selection": {
            k: afc.get(k)
            for k in (
                "current_lane",
                "current_load",
                "maps",
                "current_toolchange",
                "number_of_toolchanges",
                "current_state",
                "error_state",
                "message",
                "bypass_state",
            )
        }
        if afc
        else {
            k: mmu.get(k)
            for k in (
                "gate",
                "tool",
                "ttg_map",
                "filament",
                "filament_pos",
                "action",
                "num_toolchanges",
                "reason_for_pause",
                "spoolman_support",
                "endless_spool_enabled",
            )
        }
        if mmu
        else s.get("toolchanger"),
        "feed_evidence": {
            k: v
            for k, v in s.items()
            if re.search("filament.*sensor|AFC_extruder|AFC_buffer", k, re.IGNORECASE)
        },
        "interpretation": "Assignments and selection do not prove feed. Compare prep/load or gate status with tool_loaded, lane_loaded, filament state and current sensors.",
    }


FILAMENT = (
    r"^(?:_?filament_|afc(?:_|$)|mmu(?:_|$)|tool(?:changer| |_)|servo |.*(?:cutter|purge|runout|buffer))"
)


async def filament_status(p, detail=False):
    objects = await p.objects()
    wanted = {k: None for k in objects if re.search(FILAMENT, k, re.I) and not k.startswith("gcode_macro ")}
    s = await p.query(wanted) if wanted else {}
    out = filament(s)
    if detail:
        out["objects"] = s
    if "spoolman" in (await p.request("/server/info")).get("components", []):
        out.update(
            await collect(
                {
                    "spoolman": p.request("/server/spoolman/status"),
                    "active_spool": p.request("/server/spoolman/spool_id"),
                }
            )
        )
    return out


async def overview(p, refresh=False):
    if refresh:
        p.cache.clear()
    parts = await collect(
        {
            "info": p.request("/printer/info"),
            "server": p.request("/server/info"),
            "objects": p.objects(),
            "catalog": catalog(p),
            "files": p.request("/server/files/roots"),
            "cams": p.request("/server/webcams/list"),
            "updates": p.request("/machine/update/status", params={"refresh": "false"}),
            "system": p.request("/machine/system_info"),
            "warnings": p.query({"configfile": ["warnings"]}),
        }
    )
    cat = parts["catalog"]
    objs = parts["objects"]
    rows = cat.get("commands", {})
    return {
        "time": now(),
        "klipper": parts["info"].get("software_version"),
        "moonraker": parts["server"].get("moonraker_version"),
        "components": parts["server"].get("components"),
        "failed": parts["server"].get("failed_components"),
        "commands": len(rows),
        "registry": cat.get("registry"),
        "macros": sum(v["kind"] == "macro" for v in rows.values()),
        "objects": len(objs),
        "accessories": [
            o
            for o in objs
            if re.search(
                r"^(?:mmu$|mmu_machine|afc(?:$|_lane|_vivid)|servo |probe|mcu|toolchanger|filament_switch_sensor)",
                o,
                re.IGNORECASE,
            )
        ],
        "roots": [r["name"] for r in parts["files"] if isinstance(r, dict)],
        "cameras": [c["name"] for c in p.profile.get("cameras", []) + parts["cams"].get("webcams", [])],
        "services": parts["system"].get("system_info", {}).get("service_state", {}),
        "versions": {k: v.get("version") for k, v in parts["updates"].get("version_info", {}).items()},
        "warnings": parts["warnings"].get("configfile", {}).get("warnings") or [],
        "errors": {k: v["error"] for k, v in parts.items() if isinstance(v, dict) and "error" in v},
    }
