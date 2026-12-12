"""Evidence windows. Sensor readings are never attributed to earlier events."""

import json
import re
import shlex
import statistics
from collections import Counter
from datetime import UTC, datetime

from .discovery import catalog, filament_status, now, status
from .files import endpoint
from .transport import collect, page, safe

ISSUES = r"\b(?:error|fault|failed|failure|timeout|shutdown|jam|lost communication|unable|paused|warning|runout|traceback)\b|!!"
TOPICS = {
    "toolchange": r"MMU|AFC|tool.?change|lane|filament|buffer|spool|load|unload|purge|cutter|extruder|^T\d+",
    "first_layer": r"probe|mesh|gantry|z_tilt|offset|homing|eddy|cartographer|print_start|start_print",
    "communications": r"canbus|can0|mcu|retransmit|disconnect|serial|communication|usb|timer too close",
    "thermal": r"heater|temperature|thermistor|adc|extruder|fan",
    "services": r"systemd|klippy|moonraker|service|connection|update|version|exception",
}


def mesh_summary(mesh):
    rows = mesh.get("probed_matrix") or mesh.get("mesh_matrix") or []
    samples = [(float(z), x, y) for y, row in enumerate(rows) for x, z in enumerate(row)]
    if not samples:
        return {
            "available": False,
            "reason": "No active samples",
            "profiles": list(mesh.get("profiles", {})),
        }
    heights = [s[0] for s in samples]
    return {
        "profile": mesh.get("profile_name"),
        "samples": len(samples),
        "min_z_col_row": min(samples),
        "max_z_col_row": max(samples),
        "span_mm": round(max(heights) - min(heights), 5),
        "stddev_mm": round(statistics.pstdev(heights), 5),
        "row_means_mm": [round(statistics.mean(r), 5) for r in rows],
        "column_means_mm": [round(statistics.mean(c), 5) for c in zip(*rows, strict=False)],
    }


def event_time(line):
    match = re.search(r"\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d(?:[.,]\d+)?(?:Z|[+-]\d\d:?\d\d)?", line)
    if match:
        try:
            dt = datetime.fromisoformat(match[0].replace(",", "."))
            if dt.tzinfo:
                return dt.timestamp()
            return dt.replace(tzinfo=UTC).timestamp()
        except ValueError:
            pass
    return None


async def logs(
    p,
    source="console",
    pattern="",
    since=None,
    before=None,
    severity="",
    component="",
    limit=30,
    offset=0,
    window=131072,
):
    if window < 1:
        raise ValueError("window must be positive")
    notes = []
    if source == "console":
        events = (await p.request("/server/gcode_store", params={"count": max(500, limit + offset)}))[
            "gcode_store"
        ]
        lines = [(r["time"], r["message"]) for r in events]
    else:
        if source == "journal":
            res = await p.ssh(
                ("sudo -n " if p.profile.get("journal_sudo") else "")
                + "journalctl --no-pager --utc -o short-iso -n "
                + str(max(500, limit + offset))
            )
            if res["exit_code"]:
                return {**res, "error": "journal read failed"}
            raw = res["stdout"]
        elif source == "recorder":
            result = await p.ssh("tail -c " + str(window) + " -- " + shlex.quote(p.profile["recorder"]))
            if result["exit_code"]:
                return {**result, "error": "recorder read failed"}
            raw = result["stdout"]
        else:
            path = source + ".log" if source in ("klippy", "moonraker") else "logs/" + source
            r = await p.request(
                endpoint(path),
                raw=True,
                headers={"Range": f"bytes=-{window}", "Accept-Encoding": "identity"},
                timeout=25,
            )
            raw = r.content[-window:].decode(errors="replace")
            notes.append(r.headers.get("content-range", "tail only"))
        lines = []
        invalid = 0
        for row in raw.splitlines():
            if source == "recorder":
                try:
                    sample = json.loads(row)
                except ValueError:
                    sample = None
                if not isinstance(sample, dict):
                    invalid += 1
                    continue
                if sample.get("kind") == "heartbeat":
                    continue
                row = json.dumps(
                    {k: sample.get(k) for k in ("received_eastern", "kind", "message", "state")}
                )
            lines.append((event_time(row), row))
        if invalid:
            notes.append(f"Skipped {invalid} incomplete or invalid recorder rows.")
        notes.append("Unzoned ISO dates assumed UTC. Untimed lines excluded from time filters.")
    matches = []
    for t, line in lines:
        if since is not None and (t is None or t < since):
            continue
        if before is not None and (t is None or t >= before):
            continue
        if all(not x or re.search(x, line, re.IGNORECASE) for x in (pattern, severity, component)):
            matches.append(
                {
                    "utc": datetime.fromtimestamp(t, UTC).isoformat() if t is not None else None,
                    "message": safe(line),
                }
            )
    return {"source": source, "order": "newest first", "notes": notes, **page(matches[::-1], offset, limit)}


async def jobs(p, limit=50, offset=0, since=None, before=None):
    params = dict(limit=limit, start=offset, order="desc")
    if since is not None:
        params["since"] = since
    if before is not None:
        params["before"] = before
    result = await p.request("/server/history/list", params=params)
    rows = [
        {
            k: v
            for k, v in job.items()
            if k
            in (
                "job_id",
                "filename",
                "status",
                "start_time",
                "end_time",
                "total_duration",
                "filament_used",
                "print_duration",
                "auxiliary_data",
            )
        }
        for job in result["jobs"]
    ]
    return {"sample": len(rows), "counts": dict(Counter(j["status"] for j in rows)), "jobs": rows}


async def diagnose(p, topic, detail=False, since=None, before=None):
    regex = TOPICS.get(topic, ISSUES if topic == "general" else topic)
    matches = ISSUES + "|" + regex
    probe = await collect({"objects": p.objects()}) if topic != "services" else {"objects": []}
    objects = probe["objects"] if isinstance(probe["objects"], list) else []
    wanted = {
        k: None
        for k in objects
        if re.search(regex, k, re.IGNORECASE) and not k.startswith("gcode_macro ") and k != "configfile"
    }
    if topic == "first_layer":
        wanted.update(
            {
                k: None
                for k in ("gcode_move", "bed_mesh", "probe", "quad_gantry_level", "z_tilt")
                if k in objects
            }
        )
    if topic == "toolchange":
        wanted = {}

    async def config():
        cat = await catalog(p)
        cfg = (await p.query({"configfile": ["warnings"]}))["configfile"]
        cfg["config"] = cat["config"]
        selected = {
            k: v
            for k, v in cfg["config"].items()
            if re.search(regex, k, re.IGNORECASE)
            and not k.lower().startswith(("gcode_macro ", "save_variables"))
        }
        macros = cat["commands"]
        related = {
            k: v["calls"] for k, v in macros.items() if "calls" in v and re.search(regex, k, re.IGNORECASE)
        }
        pick = r"speed|timeout|distance|homing|spoolman|offset|endstop|sensor|pin$|load|extrude|position|mesh_|retract|purge|calibration"
        return {
            "catalog_time": cat["as_of"],
            "warnings": cfg.get("warnings"),
            "macros": related if detail else list(related),
            "settings": {
                k: {
                    x: safe(y)
                    for x, y in v.items()
                    if detail or (len(str(y)) < 110 and re.search(pick, x, re.IGNORECASE))
                }
                for k, v in selected.items()
            },
        }

    tasks = {
        "current": status(p),
        "configuration": config(),
        "recent_jobs": jobs(p, 10 if detail else 4, 0, since, before),
    }
    if wanted:
        tasks["objects"] = p.query(wanted)
    if topic in ("general", "toolchange"):
        tasks["filament_now"] = filament_status(p, detail)
    if topic in ("communications", "services", "general"):
        tasks.update(
            host=p.request("/machine/proc_stats"),
            system=p.request("/machine/system_info"),
            versions=p.request("/machine/update/status", params={"refresh": "false"}),
        )
    sources = ["console", "klippy", "moonraker"]
    if topic == "toolchange" and p.profile.get("recorder"):
        sources.append("recorder")
    if topic == "services" and p.profile.get("ssh"):
        sources.append("journal")
    for source in sources:
        tasks[source] = logs(p, source, matches, since, before, limit=35 if detail else 6)
    evidence = await collect(tasks)
    if not isinstance(probe["objects"], list):
        evidence["discovery"] = probe["objects"]
    if not detail:
        if "system_info" in evidence.get("system", {}):
            evidence["system"] = evidence["system"]["system_info"].get("service_state")
        if "version_info" in evidence.get("versions", {}):
            evidence["versions"] = {
                k: v.get("version") for k, v in evidence["versions"]["version_info"].items()
            }
        if "host" in evidence:
            evidence["host"] = {
                k: (v[-1:] if isinstance(v, list) else v) for k, v in evidence["host"].items()
            }
    obj = evidence.get("objects", {})
    if "bed_mesh" in obj:
        evidence["mesh_summary"] = mesh_summary(obj["bed_mesh"])
        if not detail:
            del obj["bed_mesh"]
    signals = Counter()
    timed = []
    for source in sources:
        for row in evidence[source].get("items", []):
            if re.search(ISSUES, row["message"], re.IGNORECASE):
                if row["utc"]:
                    timed.append((row["utc"], source, row["message"][:160]))
                for k, v in TOPICS.items():
                    if re.search(v, row["message"], re.IGNORECASE):
                        signals[k] += 1
    if not detail:
        for src in sources:
            for row in evidence[src].get("items", []):
                msg = row["message"]
                if len(msg) > 240:
                    row["message"] = msg[:180] + " … " + msg[-50:]
        settings = evidence["configuration"].get("settings", {})
        if settings:
            reduced = {k: v for k, v in settings.items() if v}
            evidence["configuration"]["settings"] = {k: reduced[k] for k in list(reduced)[:10]}
            evidence["configuration"]["more_sections"] = max(len(reduced) - 10, 0)
        for job in evidence["recent_jobs"].get("jobs", []):
            job.pop("auxiliary_data", None)
    return {
        "as_of": now(),
        "observations": evidence,
        "timestamped_error_matches": sorted(timed, reverse=True)[:12],
        "leads_only": dict(signals),
        "causality": "Matches may include old or benign events. Current sensors do not establish earlier state. No root cause inferred.",
    }
