"""Read-only snapshot. Export names and field identifiers, never values, bodies or network profiles."""

import asyncio
import csv
import json
import re

from fleet import discovery as d
from fleet import files
from fleet.transport import LOCAL, fleet


def api_rows(name, components):
    entries = d.references("moonraker.json")
    source = LOCAL / (name + ".routes.json")
    routes = json.loads(source.read_text()) if source.exists() else {}
    path = LOCAL / "qualification.json"
    qual = json.loads(path.read_text(encoding="utf8")).get(name, {}) if path.exists() else {}
    for key, entry in entries.items():
        paths = entry["http"]
        if any(path.startswith("GET ") and qual.get(path[4:]) for path in paths):
            evidence = "live GET"
        elif key == "printer.objects.subscribe" and qual.get("subscribe"):
            evidence = "live WS"
        elif key == "printer.objects.query" and qual.get("objects"):
            evidence = "live POST query"
        elif key in ("printer.gcode.help", "printer.objects.list", "printer.info", "server.files.list"):
            evidence = "live GET"
        elif any(r in routes for r in paths):
            evidence = "installed module source, not executed"
        elif key.startswith("notify_"):
            evidence = "event, availability conditional"
        elif entry["group"] in components:
            evidence = "component present, method unverified"
        else:
            evidence = "upstream or extension only, availability unverified"
        entry["qualification"] = evidence
    return entries


async def inspect(p):
    ov = await d.overview(p, True)
    if ov["errors"]:
        raise RuntimeError(ov["errors"])
    cat = await d.catalog(p)
    names = await p.objects()
    fields = {}
    for i in range(0, len(names), 35):
        group = names[i : i + 35]
        data = await p.query(dict.fromkeys(group))
        fields.update({name: sorted(data.get(name, {})) for name in group})
    tree = await files.hierarchy(p)
    if tree["missing"]:
        raise RuntimeError(tree["missing"])
    cmds = []
    for k, v in cat["commands"].items():
        sig = v["parameters"]
        if isinstance(sig, dict):
            if v["kind"] == "macro":
                params = "inferred " + " ".join(sorted(sig))
            else:
                params = (
                    sig["source"]
                    + " "
                    + " ".join(sorted(set(sig["names"]) | set(sig.get("inferred_defaults", {}))))
                )
        else:
            params = "unknown"
        deps = ",".join(v.get("calls", []) + v.get("dependencies", [])) or (
            sig.get("module", "target registration") if isinstance(sig, dict) else "target registration"
        )
        cmds.append(
            [
                p.name,
                v["kind"],
                k,
                params,
                "ack + concurrent events",
                "gcode",
                deps,
                "live " + "+".join(v["reported_by"]),
                "execution untested",
            ]
        )
    for k, vals in fields.items():
        cmds.append(
            [
                p.name,
                "object",
                k,
                "field subset or null",
                " ".join(vals) or "empty at sample",
                "query_objects",
                "Klippy connection",
                "live query",
                "fields conditional",
            ]
        )
    for k in cat["sections"]:
        cmds.append(
            [
                p.name,
                "section",
                k,
                "section regex",
                "loaded settings",
                "configuration",
                "configfile",
                "live config",
                "disk may differ",
            ]
        )
    for k in ov["components"]:
        cmds.append(
            [
                p.name,
                "component",
                k,
                "see moonraker.json",
                "native",
                "moonraker",
                "Moonraker",
                "live component",
                "methods version dependent",
            ]
        )
    for k, row in api_rows(p.name, ov["components"]).items():

        def format_value(value):
            return (
                " ".join(value)
                if isinstance(value, list) and value
                else "see native schema"
                if not value
                else str(value)
            )

        cmds.append(
            [
                p.name,
                "api",
                k,
                format_value(row["parameters"]),
                format_value(row["returns"]),
                row["tool"],
                row["group"],
                row["qualification"],
                "version, transport and authentication dependent",
            ]
        )
    for k in ov["services"]:
        cmds.append(
            [
                p.name,
                "service",
                k,
                "service",
                "state or action acknowledgement",
                "control / moonraker",
                "machine",
                "live service list",
                "control untested",
            ]
        )
    summary = {
        k: ov[k]
        for k in (
            "commands",
            "registry",
            "macros",
            "objects",
            "klipper",
            "moonraker",
            "components",
            "roots",
        )
    }
    summary.update(
        config_files=len(tree["files"]),
        sections=len(cat["sections"]),
        webcams=len(ov["cameras"]),
        warning_count=len(ov["warnings"]),
    )
    print(p.name, summary["commands"], len(names), len(tree["files"]), len(cat["sections"]), len(cmds))
    return cmds, summary


async def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    try:
        results = await asyncio.gather(*(inspect(p) for p in (await fleet.load()).values()))
        rows = [r for c, _ in results for r in c]
        summary = {c[0][0]: s for c, s in results}
        for cell in [field for row in rows for field in row]:
            if re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|https?://|@|BEGIN PRIVATE", cell):
                raise RuntimeError("Inspect private data before export")
        with (LOCAL / "matrix.csv").open("w", encoding="utf8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                [
                    "printer",
                    "kind",
                    "capability",
                    "parameters",
                    "returns",
                    "implemented_via",
                    "dependencies",
                    "evidence",
                    "limits",
                ]
            )
            writer.writerows(rows)
        (LOCAL / "fleet.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    finally:
        await fleet.close()


if __name__ == "__main__":
    asyncio.run(main())
