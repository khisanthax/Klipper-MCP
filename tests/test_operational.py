"""Reproduce short incident windows using Moonraker's asymmetric time filters."""

import asyncio

import pytest
from test_fleet import sim as sim

from fleet import diagnostics, discovery, workflows
from fleet.transport import Failure
from scripts.diagnostic_check import Source
from scripts.operation_check import check


async def test_simulated_operations_over_stdio():
    await check()


class History(Source):
    def __init__(self):
        super().__init__([])
        self.pages = []
        self.rows = [
            (110, 120, "error"),
            (108, 115, "cancelled"),
            (102, 109, "interrupted"),
            (1, 100, "klippy_shutdown"),
            (0, 99, "completed"),
        ]

    async def request(self, path, **kwargs):
        if path != "/server/history/list":
            return await super().request(path, **kwargs)
        params = kwargs["params"]
        self.pages.append(params)
        return {
            "jobs": [
                dict(start_time=start, end_time=end, status=status, job_id=str(i), filename="demo")
                for i, (start, end, status) in enumerate(self.rows)
                if ("before" not in params or (end is not None and end < params["before"]))
                and ("since" not in params or start > params["since"])
            ][: params["limit"]]
        }


async def test_long_print_ending_in_short_window():
    p = History()
    result = await diagnostics.diagnose(p, "general", since=100, before=120)
    page = result["observations"]["recent_jobs"]
    assert page["counts"] == {"cancelled": 1, "interrupted": 1, "klippy_shutdown": 1}
    assert page["sample"] == len(page["jobs"]) == 3
    assert p.pages == [dict(limit=4, start=0, order="desc", before=120)]
    trends = await workflows.trends(p, 8, 100, 120, 1024, "console")
    assert trends["statuses"] == page["counts"]
    assert trends["by_file"]["demo"]["failure_examples"] == ["3"]
    assert len(p.pages) == 2
    native = await diagnostics.jobs(p, since=100, before=120)
    assert native["counts"] == {"cancelled": 1, "interrupted": 1}
    assert p.pages[-1]["since"] == 100


async def test_no_inferred_end_for_open_or_damaged_rows():
    p = History()
    p.rows = [
        (105, None, "in_progress"),
        (95, None, "interrupted"),
        (1, "bad", "error"),
        (0, 100, "completed"),
    ]
    result = await diagnostics.diagnose(p, "general", since=100)
    page = result["observations"]["recent_jobs"]
    assert page["counts"] == {"in_progress": 1, "completed": 1}
    assert page["invalid_times"] == 1
    assert len(p.pages) == 1


async def test_single_listing_and_refresh(sim):
    s, p = sim

    def listings():
        return sum(path == "/printer/objects/list" for _, path, _ in s.calls)

    async with asyncio.timeout(5):
        await asyncio.gather(p.objects(), discovery.catalog(p), discovery.catalog(p))
        assert listings() == 1
        s.objects["gcode_macro RUNTIME"] = {}
        fresh = await discovery.catalog(p, refresh=True)
        assert fresh["commands"]["RUNTIME"]["reported_by"] == ["object"]
        assert "gcode_macro RUNTIME" in await p.objects()
        assert listings() == 2
        p.cache.clear()
        await diagnostics.diagnose(p, "toolchange")
        assert listings() == 3


async def test_bad_object_page_does_not_poison_next_read(sim, monkeypatch):
    _, p = sim
    request = p.request

    async def malformed(path, *a, **kwargs):
        if path.endswith("/objects/list"):
            return {"objects": ["gcode_macro PRESENT", None]}
        return await request(path, *a, **kwargs)

    monkeypatch.setattr(p, "request", malformed)
    with pytest.raises(Failure, match="object list"):
        await p.objects()
    partial = await discovery.catalog(p)
    assert partial["coverage"]["sources"]["objects"] == {"state": "partial", "count": 1, "skipped": 1}
    assert partial["commands"]["PRESENT"]["reported_by"] == ["object"]
    assert "B" in partial["commands"]
    monkeypatch.setattr(p, "request", request)
    assert "gcode_macro A" in await p.objects()
    assert "PRESENT" not in (await discovery.catalog(p))["commands"]


async def test_visible_reason_on_long_lead_and_count_untimed_lines():
    message = "no errors " + "ordinary " * 35 + "MCU shutdown at startup" + " more" * 80
    p = Source([{"time": 120, "message": message}, {"time": None, "message": "AFC fault"}])
    compact = await diagnostics.diagnose(p, "general", since=100)
    assert "MCU shutdown" in compact["timestamped_error_matches"][0][-1]
    assert len(compact["timestamped_error_matches"][0][-1]) <= 160
    console = compact["observations"]["console"]
    assert "MCU shutdown" in console["items"][0]["message"]
    assert console["excluded_untimed"] == 1
    full = await diagnostics.diagnose(p, "general", detail=True, since=100)
    assert full["observations"]["console"]["items"][0]["message"] == message
    assert (await diagnostics.logs(p))["total"] == 2


async def test_malformed_optional_services_leave_overview_usable(sim, monkeypatch):
    _, p = sim
    request = p.request

    async def request_with_gaps(path, *args, **kwargs):
        if path == "/machine/update/status":
            return {"version_info": {"system": None, "component": {"version": "2"}}}
        if path == "/server/webcams/list":
            return {"webcams": [None, {"name": "test"}]}
        if path == "/machine/system_info":
            return {"system_info": None}
        return await request(path, *args, **kwargs)

    monkeypatch.setattr(p, "request", request_with_gaps)
    overview = await discovery.overview(p, refresh=True)
    assert overview["commands"] and overview["versions"]["component"] == "2"
    assert overview["cameras"] == ["test"] and overview["services"] == {}
    assert {"updates", "cams", "system"} <= overview["errors"].keys()
    assert sum(path == "/printer/objects/list" for _, path, _ in sim[0].calls) == 1
