"""Evidence comparisons independent of transport and controller version."""

import asyncio
import json
import re
from collections import Counter

from .diagnostics import ISSUES, incident_jobs, is_issue, logs
from .files import diff
from .transport import collect, safe


async def loaded(p, search):
    cfg = (await p.query({"configfile": ["config"]}))["configfile"]["config"]
    return {k: v for k, v in cfg.items() if re.search(search, k, re.I)}


async def compare(p, q, search, offset, limit):
    a, b = await asyncio.gather(loaded(p, search), loaded(q, search))

    def dump(v):
        return safe(json.dumps(v, sort_keys=True, indent=2))

    return {
        "left_sections": len(a),
        "right_sections": len(b),
        **diff(dump(a), dump(b), p.name, q.name, offset, limit),
    }


async def verify(p, expected, timeout):
    """Poll after an explicit restart. Never resubmit a start or restart."""
    if not expected:
        raise ValueError("Provide expected loaded sections and options")
    loop = asyncio.get_running_loop()
    until = loop.time() + timeout
    final = {"verified": False}
    while True:
        try:
            data = await p.query(
                {"webhooks": ["state", "state_message"], "configfile": ["config", "warnings"]}
            )
            state = data.get("webhooks", {}).get("state")
            cfg = data.get("configfile", {})
            values = cfg.get("config", {})
            mismatches = []
            for section, opts in expected.items():
                if section not in values:
                    mismatches.append(section)
                else:
                    for option, v in opts.items():
                        if values[section].get(option) != str(v):
                            mismatches.append(f"{section}.{option}")
            final = {
                "verified": state == "ready" and not mismatches,
                "state": state,
                "mismatches": mismatches,
                "warnings": cfg.get("warnings"),
            }
            if final["verified"]:
                break
        except (OSError, KeyError, ValueError, RuntimeError) as e:
            final = {"verified": False, "error": safe(e)}
        if loop.time() >= until:
            break
        await asyncio.sleep(min(1, until - loop.time()))
    return final


def changes(rows):
    counts = Counter()
    unnumbered = 0
    for event in rows:
        msg = event["message"]
        if not is_issue(msg):
            continue
        index = re.search(
            r"(?:tool[ _-]?change|swap)(?:\s+(?:no\.?|number|count))?\s*[#:=]?\s*(\d+)", msg, re.I
        )
        if index:
            counts[index[1]] += 1
        else:
            unnumbered += 1
    return {"error_lines_by_explicit_change_number": dict(counts), "other_error_lines": unnumbered}


async def trends(p, limit, since, before, window, source):
    sample = await collect(
        {
            "jobs": incident_jobs(p, limit, since, before),
            "events": logs(p, source, ISSUES, since, before, limit=limit, window=window, issue_only=True),
        }
    )
    data = sample["jobs"].get("jobs", [])
    grouped = {}
    for j in data:
        row = grouped.setdefault(
            j.get("filename", ""), {"states": Counter(), "durations": [], "failure_examples": []}
        )
        row["states"][j["status"]] += 1
        if j.get("print_duration") is not None:
            row["durations"].append(j["print_duration"])
        if j["status"] in ("error", "klippy_shutdown", "klippy_disconnect"):
            row["failure_examples"].append(j.get("job_id"))
    return {
        "statuses": sample["jobs"].get("counts"),
        **{
            key: sample["jobs"][key]
            for key in ("examined", "invalid_times", "window")
            if key in sample["jobs"]
        },
        "by_file": grouped,
        **changes(sample["events"].get("items", [])),
        "source": source,
        "sampled_matches": len(sample["events"].get("items", [])),
        "errors": {k: v["error"] for k, v in sample.items() if "error" in v},
        "limits": "Only explicit change numbers on matching error lines. A repeated line need not be a separate failure. Job outcomes are independent observations.",
    }
