"""Native BTT MMS observations. Keep firmware sensor values in their original units."""

import re

DEVICE = r"^(?:mms(?: |$)|(?:mcu|temperature_sensor|temperature_combined|heater_generic|heater_fan|aht10|neopixel) vivid(?:_|$))"
COMMAND = r"^_?(?:MMS(?:_[A-Z0-9_]+|\d*)|VIVID_[A-Z0-9_]+)$"
LOG = r"(?<![a-z])(?:MMS(?=[^a-z]|$)|ViViD(?=[ _:]|$)|RFID(?=[ _:]|$))"


def detected(names):
    return any(re.fullmatch(r"mms(?: slot \d+)?", name, re.I) for name in names)


def fields(row, names):
    if not isinstance(row, dict):
        return {}
    return {k: row[k] for k in names.split() if k in row}


def snapshot(objects):
    objects = {k.lower() if k.lower().startswith("mms") else k: v for k, v in objects.items()}
    root = objects.get("mms")
    root = root if isinstance(root, dict) else {}
    slots = {}
    notes = []
    nested = root.get("slots")
    if isinstance(nested, dict):
        slots.update({str(i): row for i, row in nested.items() if re.fullmatch("[0-9]{1,8}", str(i))})
    for name, row in objects.items():
        match = re.fullmatch(r"mms slot ([0-9]{1,8})", name, re.I)
        if match and isinstance(row, dict):
            slots[match[1]] = {
                **fields(
                    slots.get(match[1]),
                    "slot_num filament_material filament_color spool_id buffer_index selector_index drive_index",
                ),
                **row,
            }
    lanes = []
    for key in sorted(slots, key=lambda k: (len(k), k)):
        row = fields(
            slots[key],
            "slot_num selector inlet gate runout outlet entry buffer_index selector_index drive_index filament_material filament_color spool_id cleanup_required is_empty",
        )
        row.setdefault("slot_num", int(key))
        lanes.append(row)
        if row.get("cleanup_required") is True:
            notes.append(f"Slot {key} reports cleanup_required")
    swap = fields(objects.get("mms swap"), "is_running slot_num_to mapping")
    if "mapping" in swap and not isinstance(swap["mapping"], dict):
        del swap["mapping"]
    if "mapping" in swap:
        swap["mapping"] = {str(k): v for k, v in swap["mapping"].items() if str(k).isdecimal()}
    recovery = fields(
        root.get("recovery"),
        "pending resuming kind stage slot physical_slot pause_slot exhausted_slot clear_required reason prepared return_valid",
    )
    finish = fields(root.get("finish"), "active running error")
    cutter = fields(objects.get("mms cut"), "cutter_sensor_state")
    cutter.update(fields(objects.get("mms eject"), "cutter_return_pending"))
    buffers = root.get("buffers")
    buffers = (
        {
            str(k): fields(
                v,
                "pct volume target_percentage is_activating is_freezing stroke_is_measured low_warning idle_refill_blocked",
            )
            for k, v in buffers.items()
        }
        if isinstance(buffers, dict)
        else {}
    )
    for key, row in buffers.items():
        for flag in ("low_warning", "idle_refill_blocked"):
            if row.get(flag) is True:
                notes.append(f"Buffer {key} reports {flag}")
    for label, row, flag in (
        ("Recovery", recovery, "pending"),
        ("Recovery", recovery, "clear_required"),
        ("Cutter", cutter, "cutter_return_pending"),
        ("Finish", finish, "error"),
    ):
        if row.get(flag) is True or (flag == "error" and row.get(flag)):
            notes.append(f"{label} reports {flag}")
    if not root:
        notes.append("Controller status unavailable")
    if not lanes:
        notes.append("Slot readings unavailable")
    motors = root.get("steppers")
    drives = {}
    for group in ("selectors", "drives"):
        rows = motors.get(group) if isinstance(motors, dict) else None
        if isinstance(rows, dict):
            drives[group] = {
                str(k): fields(v, "focus_slot is_running forward move_type move_status steps_moved")
                for k, v in rows.items()
            }
    return {
        "controller": "BTT MMS",
        "lanes": lanes,
        "selection": {**fields(root, "loading_slots exit_sensor_state"), **swap},
        "feed_evidence": {k: v for k, v in objects.items() if re.search("filament.*sensor", k, re.I)},
        "buffers": buffers,
        "steppers": drives,
        "recovery": recovery,
        "finish": finish,
        "cutter": cutter,
        "purge": fields(objects.get("mms purge"), "retraction_debt"),
        "dryer": fields(root.get("dryer"), "is_heating temperature start_at finish_at material_name"),
        "telemetry": {
            k: fields(v, "temperature humidity target power rpm speed mcu_version")
            for k, v in objects.items()
            if re.search(DEVICE, k, re.I) and not k.lower().startswith("mms")
        },
        "attention": notes,
        "interpretation": "Current observations only. Mapping, spool metadata and swap targets cannot establish feed. Compare slot sensors, exit state and toolhead evidence. Missing values are unknown.",
    }


def commands(cat):
    sections = [k for k in cat["config"] if re.fullmatch(r"mms(?: [\w.-]+)*", k, re.I)]
    groups = {}
    for name in sorted(cat["commands"]):
        if not re.fullmatch(COMMAND, name):
            continue
        part = name.removeprefix("MMS_").split("_", 1)[0]
        if name.startswith("_"):
            group = "internal"
        elif name.startswith("VIVID_"):
            group = "vivid"
        elif re.fullmatch(r"MMS[0-9]+", name):
            group = "numeric"
        elif part in {
            "RFID",
            "DRYER",
            "BUFFER",
            "LED",
            "SLOT",
            "SWAP",
            "BRUSH",
            "AUTOLOAD",
            "CUT",
            "PURGE",
            "TRAY",
        }:
            group = part.lower()
        elif part in {
            "SELECT",
            "UNSELECT",
            "LOAD",
            "UNLOAD",
            "EJECT",
            "POP",
            "PRELOAD",
            "PRE",
            "PREPARE",
            "MOVE",
            "CHANGE",
        }:
            group = "path"
        elif part in {"CHECK", "STATUS", "INFO", "LOG", "SAMPLE", "TEST"}:
            group = "diagnostics"
        elif part in {"PAUSE", "RESUME", "FINISH", "STOP", "DISABLE"}:
            group = "job"
        else:
            group = "other"
        groups.setdefault(group, []).append(name)
    return {
        "sections": sorted(sections),
        "groups": groups,
        "as_of": cat["as_of"],
        "sources": cat["coverage"]["sources"],
        "note": "Inspect parameters before use. Commands can move hardware, heat or overwrite data.",
    }
