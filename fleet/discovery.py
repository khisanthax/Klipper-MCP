import json
import math
import re
from datetime import UTC, datetime

from . import mms
from .commands import inventory
from .transport import ROOT, collect, safe


def now():
    return datetime.now(UTC).isoformat()


def references(file):
    path = ROOT / "docs" / file
    if not path.is_file():
        path = ROOT / "fleet" / "catalogs" / file
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else {}


async def catalog(p, refresh=False):
    async def fetch():
        return await inventory(p, references("klipper.json"), now, refresh)

    def complete_listing(data):
        return data["coverage"]["sources"]["objects"]["state"] in ("available", "empty")

    return await p.cached("catalog", fetch, refresh=refresh, cache_if=complete_listing)


async def trace(p, name, refresh=False):
    cat = await catalog(p, refresh)
    rows = cat["commands"]
    name = name.upper()
    if name not in rows and not refresh:
        return await trace(p, name, True)
    entry = rows.get(name)
    if not entry:
        return {
            "advertised": False,
            "parameters": "unknown",
            "coverage": cat["coverage"],
            "upstream": references("klipper.json").get(name),
            "execution": "gcode",
        }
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
        coverage=cat["coverage"],
        **entry,
        graph=graph,
        callers=[k for k, v in rows.items() if name in v.get("calls", [])],
        note="Literal references only. Inspect templates for dynamic calls.",
    )
    if "section" in entry:
        data.update(await collect({"runtime": p.query({entry["section"]: None})}))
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
        if not isinstance(s, dict) or not any(isinstance(s.get(k), dict) and s[k] for k in fields):
            raise ValueError("No usable printer status objects")
        s = {k: v for k, v in s.items() if isinstance(v, dict)}
    except Exception as e:
        p.cache.clear()
        try:
            server = await p.request("/server/info")
            return {
                "moonraker": server.get("moonraker_version"),
                "klipper": server.get("klippy_state"),
                "query_error": safe(e),
            }
        except Exception as fallback:
            return {"error": safe(fallback), "query_error": safe(e)}
    state = s.get("webhooks", {}).get("state")
    if state != "ready":
        p.cache.clear()
    stats = s.get("print_stats", {})
    d = None
    for key in ("display_status", "virtual_sdcard"):
        value = s.get(key, {}).get("progress")
        if type(value) in (int, float) and 0 <= value <= 1:
            d = value
            break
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
    duration = stats.get("print_duration")
    if d and stats.get("state") == "printing" and type(duration) in (int, float) and duration > 0:
        try:
            eta = duration * (1 - d) / d
            if math.isfinite(eta):
                out["linear_eta_seconds"] = round(eta)
        except OverflowError:
            pass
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


def filament(s, *, native=False):
    afc = s.get("AFC", {})
    mmu = s.get("mmu", {})
    if not afc and not mmu and (native or mms.detected(s)):
        return mms.snapshot(s)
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


async def command_groups(p):
    return mms.commands(await catalog(p))


async def filament_status(p, detail=False):
    objects = await p.objects()
    native = mms.detected(objects)
    wanted = {
        k: None
        for k in objects
        if (re.search(FILAMENT, k, re.I) or (native and re.search(mms.DEVICE, k, re.I)))
        and not k.startswith("gcode_macro ")
    }
    s = await p.query(wanted) if wanted else {}
    out = filament(s, native=native)
    if native:
        if out["controller"] != "BTT MMS":
            out["mms"] = mms.snapshot(s)
        if detail:
            out.update(await collect({"mms_commands": command_groups(p)}))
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
    errors = {k: v["error"] for k, v in parts.items() if isinstance(v, dict) and "error" in v}

    def field(source, *keys, expected=dict):
        value = parts[source]
        for key in keys:
            if not isinstance(value, dict):
                break
            value = value.get(key)
        else:
            if isinstance(value, expected):
                return value
        errors.setdefault(source, "Unexpected discovery response")
        return expected()

    def names(source, entries):
        result = []
        for entry in entries:
            if isinstance(entry, dict) and isinstance(entry.get("name"), str):
                result.append(entry["name"])
            else:
                errors.setdefault(source, "Skipped malformed discovery entry")
        return result

    cat = field("catalog")
    objs = parts["objects"]
    rows = cat.get("commands", {})
    versions = {}
    for key, item in field("updates", "version_info").items():
        if isinstance(item, dict):
            versions[key] = item.get("version")
        else:
            errors.setdefault("updates", "Skipped malformed version entry")
    info = field("info")
    server = field("server")
    return {
        "time": now(),
        "klipper": info.get("software_version"),
        "moonraker": server.get("moonraker_version"),
        "components": server.get("components"),
        "failed": server.get("failed_components"),
        "commands": len(rows),
        "registry": cat.get("registry"),
        "coverage": cat.get("coverage"),
        "macros": sum(v["kind"] == "macro" for v in rows.values()),
        "objects": len(objs) if isinstance(objs, list) else None,
        "accessories": [
            o
            for o in (objs if isinstance(objs, list) else [])
            if re.search(
                r"^(?:mms(?:$| slot )|mmu$|mmu_machine|afc(?:$|_lane|_vivid)|servo |probe|mcu|toolchanger|filament_switch_sensor)",
                o,
                re.IGNORECASE,
            )
        ],
        "roots": names("files", field("files", expected=list)),
        "cameras": names("cams", p.profile.get("cameras", []) + field("cams", "webcams", expected=list)),
        "services": field("system", "system_info").get("service_state") or {},
        "versions": versions,
        "warnings": field("warnings", "configfile").get("warnings") or [],
        "errors": errors,
    }
