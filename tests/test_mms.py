"""Synthetic MMS fixtures. Never send hardware commands to a configured profile."""

import pytest

from fleet import actions, diagnostics, discovery, mms
from fleet.transport import Failure
from scripts.diagnostic_check import Source


class Device(Source):
    name = "fixture"

    def __init__(self):
        super().__init__([{"time": 50, "message": "MMS_SWAP failed", "type": "response"}])
        self.sent = []
        self.data = {
            "mms": {
                "slots": {"1": {"is_empty": True}, "0": {"gate": None}},
                "exit_sensor_state": "unknown",
                "buffers": {"0": {"low_warning": True, "pct": 0}},
                "steppers": {"drives": {"0": {"focus_slot": 0}}},
                "recovery": {"pending": True, "physical_slot": 0},
                "dryer": {"is_heating": False},
            },
            "mms slot 0": {"gate": 0, "cleanup_required": True},
            "mms swap": {"mapping": {"0": 1, "filename": "sample"}, "is_running": False},
            "mms eject": {"cutter_return_pending": True},
            "mms purge": {"retraction_debt": 2},
            "aht10 ViViD_Dryer_R": {"humidity": 32},
            "gcode_macro MMS_LOAD": {},
            "gcode": {"commands": {"MMS_LOAD": {}, "MMS_RFID_READ": {}, "G28": {}}},
            "configfile": {"config": {"mms rfid reader": {}}},
        }

    async def objects(self, **kwargs):
        return list(self.data)

    async def query(self, wanted):
        return {k: self.data[k] for k in wanted if k in self.data}

    async def request(self, path, **kwargs):
        if path == "/server/info":
            return {"components": []}
        return await super().request(path, **kwargs)

    async def cached(self, key, fetch, **kwargs):
        return await fetch()

    async def rpc(self, method, args, timeout):
        self.sent.append(args["script"])
        return {"result": "ok"}


async def test_native_mms():
    p = Device()
    compact = await discovery.filament_status(p)
    assert compact["controller"] == "BTT MMS"
    assert compact["lanes"] == [
        {"slot_num": 0, "gate": 0, "cleanup_required": True},
        {"slot_num": 1, "is_empty": True},
    ]
    assert compact["selection"]["mapping"] == {"0": 1}
    assert compact["buffers"]["0"]["pct"] == 0
    assert compact["steppers"]["drives"]["0"]["focus_slot"] == 0
    assert compact["recovery"]["physical_slot"] == 0
    assert compact["telemetry"]["aht10 ViViD_Dryer_R"]["humidity"] == 32
    assert compact["purge"]["retraction_debt"] == 2
    assert len(compact["attention"]) == 4
    assert "mms_commands" not in compact
    detail = await discovery.filament_status(p, True)
    assert detail["mms_commands"]["groups"] == {"path": ["MMS_LOAD"], "rfid": ["MMS_RFID_READ"]}
    assert detail["mms_commands"]["sections"] == ["mms rfid reader"]
    assert "gcode_macro MMS_LOAD" not in detail["objects"]
    assert p.sent == []


async def test_command_gate():
    p = Device()
    for name, params in [("MMS_MISSING", {}), ("MMS_LOAD", {"SLOT": "0\nG28"}), ("MMS_LOAD", {"A\nB": 0})]:
        with pytest.raises((Failure, ValueError)):
            await actions.control(p, name, params, 30, False)
    assert not p.sent
    result = await actions.control(p, "mms_load", {"slot": 0}, 30, False)
    assert p.sent == ["MMS_LOAD SLOT=0"]
    assert result["physical_completion"].startswith("Unverified")


async def test_mms_incident():
    p = Device()
    for topic in ("mms", "toolchange"):
        report = await diagnostics.diagnose(p, topic)
        assert report["observations"]["filament_now"]["controller"] == "BTT MMS"
        assert report["timestamped_error_matches"][0][-1] == "MMS_SWAP failed"
    assert p.sent == []


def test_partial_and_other_controllers():
    assert discovery.filament({"AFC_vivid unit": {}, "AFC": {"current_load": 0}})["controller"] == "AFC"
    assert not mms.detected(["mms2", "gcode_macro MMS", "AFC_vivid unit"])
    partial = discovery.filament({"mms slot 0": {"inlet": 1}})
    assert "Controller status unavailable" in partial["attention"]
    assert discovery.filament({"mms": {"slots": None, "buffers": None}})["lanes"] == []


async def test_unknown_outcome_is_never_replayed():
    p = Device()

    async def uncertain(method, args, timeout):
        p.sent.append(args["script"])
        return {"result": None}

    p.rpc = uncertain
    with pytest.raises(Failure, match="unknown"):
        await actions.control(p, "MMS_LOAD", {}, 30, False)
    assert p.sent == ["MMS_LOAD"]


async def test_missing_objects_and_catalog(monkeypatch):
    p = Device()

    async def partial(wanted):
        return {}

    async def offline(*args):
        raise RuntimeError("offline")

    p.query = partial
    monkeypatch.setattr(discovery, "catalog", offline)
    result = await discovery.filament_status(p, True)
    assert result["controller"] == "BTT MMS"
    assert result["lanes"] == []
    assert "error" in result["mms_commands"]
    assert p.sent == []


def test_version_variants():
    result = mms.commands(
        {
            "commands": dict.fromkeys(
                ["MMS07", "_MMS_PRIVATE", "MMS_PAUSE", "MMS_DRYER_STOP", "VIVID_CLEAR", "MMU_LOAD", "MMSX"]
            ),
            "as_of": "fixture",
            "config": {},
            "coverage": {"sources": {}},
        }
    )
    assert result["groups"] == {
        "internal": ["_MMS_PRIVATE"],
        "numeric": ["MMS07"],
        "job": ["MMS_PAUSE"],
        "dryer": ["MMS_DRYER_STOP"],
        "vivid": ["VIVID_CLEAR"],
    }
