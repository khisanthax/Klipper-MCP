"""Synthetic log evidence, independent of user printers and accounts."""

import json

import httpx
import pytest

from fleet import diagnostics as d
from fleet import workflows
from scripts.diagnostic_check import Source, cases, evaluate


def event(message, stamp=100, kind="response"):
    return {"time": stamp, "message": message, "type": kind}


async def test_noise_does_not_hide_failures():
    rows = [event("AFC toolchange #8 failed", 10)]
    rows.extend(event("AFC timeout configured to 30", 11 + i) for i in range(45))
    rows.append(event('RESPOND MSG="AFC error toolchange #9"', 58, "command"))
    p = Source(rows)
    for detail in (False, True):
        result = await d.diagnose(p, "toolchange", detail)
        assert [r[-1] for r in result["timestamped_error_matches"]] == [rows[0]["message"]]
        assert result["leads_only"]["toolchange"] == 1
        assert result["observations"]["console"]["total"] == len(rows)
    assert (await d.logs(p, pattern="error"))["total"] == 1
    trend = await workflows.trends(p, 2, None, None, 131072, "console")
    assert trend["error_lines_by_explicit_change_number"] == {"8": 1}
    assert (await d.diagnose(p, "toolchange", since=11))["timestamped_error_matches"] == []


async def test_recover_partial_console_evidence():
    rows = [
        None,
        event("MCU shutdown", None),
        event("AFC error", float("inf")),
        event("!! jam", 101),
        {"time": 102},
        event("error", 103),
    ]
    result = await d.logs(Source(rows), since=101, before=103)
    assert result["total"] == 1 and result["items"][0]["message"] == "!! jam"
    assert result["notes"]
    rows = (await d.logs(Source(rows)))["items"]
    assert sum(item["utc"] is None for item in rows) == 2


async def test_raw_log_and_recorder_windows():
    class Fixture(Source):
        profile = {"recorder": "synthetic"}

        async def ssh(self, *args):
            return {
                "exit_code": 0,
                "stdout": json.dumps(
                    {
                        "received_eastern": "2026-02-02T11:00:01-0500",
                        "kind": "alert",
                        "message": "MMU issue detected",
                        "state": "paused",
                    }
                ),
            }

        async def request(self, path, **kwargs):
            if path.endswith(".log"):
                return httpx.Response(
                    200,
                    content=b"2026-02-02 16:00:01,100 MCU shutdown\n2026-02-02 16:00:02,100 No error reported\n",
                )
            return await super().request(path, **kwargs)

    p = Fixture([])
    start = d.event_time("2026-02-02T16:00:01Z")
    result = await d.diagnose(p, "toolchange", since=start, before=start + 2)
    assert [t[1] for t in result["timestamped_error_matches"]] == ["moonraker", "klippy", "recorder"]
    assert len((await d.logs(p, source="moonraker", pattern="no error"))["items"]) == 1


@pytest.mark.parametrize(
    "line",
    [
        "No jam detected, but MCU shutdown",
        "error count=0.25",
        "AFC timeout waiting for sensor",
        "no errors reported earlier. MMU toolchange #19 failed",
        "!! timeout = 0",
        "MCU communication failure",
    ],
)
def test_negative_phrase_cannot_suppress_another_fault(line):
    result = workflows.changes([{"message": line}])
    assert result["other_error_lines"] + sum(result["error_lines_by_explicit_change_number"].values()) == 1


async def test_review_coverage():
    # Preserve case independence and detect regressions without turning
    # individual sentences into rules in the server.
    combined = [m for split in ("development", "challenge", "review") for _, _, m in cases(split)]
    assert len(combined) == len(set(combined)) == 168
    scores, _ = await evaluate("review")
    for old, new in scores.values():
        assert new["TP"] > old["TP"]
        assert new["FP"] <= old["FP"]


async def test_development_regression():
    assert len(list(cases("development"))) == 80
    assert len(list(cases("challenge"))) == 40
    assert not ({m for _, _, m in cases("challenge")} & {m for _, _, m in cases("development")})
    scores, _ = await evaluate("development")
    for old, new in scores.values():
        assert new["FP"] < old["FP"] and new["FN"] < old["FN"]


@pytest.mark.parametrize(
    "line", ["Lane 0 error during swap", "MCU 0 shutdown", "Gate 0 jam", "T0 unload failed"]
)
def test_zero_index_is_not_a_zero_count(line):
    assert d.is_issue(line)


@pytest.mark.parametrize(
    "message,expected",
    [
        ("Lost communication with MCU 'primary'", "communications"),
        ("Moonraker: download failed", "services"),
        ("AFC_lane lane1: filament jam", "toolchange"),
        ("MMU_ENCODER: load failed", "toolchange"),
    ],
)
async def test_topic_separation(message, expected):
    result = await d.diagnose(Source([event(message)]), "general")
    assert expected in result["leads_only"]
    if expected != "toolchange":
        assert "toolchange" not in result["leads_only"]


async def test_fault_in_partial_data_does_not_discard_other_sources():
    class Broken(Source):
        async def request(self, path, **kwargs):
            if path == "/machine/update/status":
                return {"version_info": {"system": None}}
            if path == "/machine/system_info":
                return {"system_info": None}
            if path == "/machine/proc_stats":
                return None
            return await super().request(path, **kwargs)

    result = await d.diagnose(Broken([event("MCU shutdown")]), "general")
    assert result["timestamped_error_matches"] and not any(
        k.startswith("_") for k in result["observations"]["console"]
    )
