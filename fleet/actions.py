import re

from . import mms
from .discovery import catalog
from .transport import Failure

ROUTES = {
    "start": "/printer/print/start",
    "pause": "/printer/print/pause",
    "resume": "/printer/print/resume",
    "cancel": "/printer/print/cancel",
    "emergency_stop": "/printer/emergency_stop",
    "restart": "/printer/restart",
    "firmware_restart": "/printer/firmware_restart",
    "shutdown": "/machine/shutdown",
    "reboot": "/machine/reboot",
    "power": "/machine/device_power/device",
    "service_restart": "/machine/services/restart",
    "service_stop": "/machine/services/stop",
    "service_start": "/machine/services/start",
    "queue_add": "/server/job_queue/job",
    "queue_pause": "/server/job_queue/pause",
    "queue_start": "/server/job_queue/start",
    "queue_jump": "/server/job_queue/jump",
    "queue_delete": "/server/job_queue/job",
}


def render(script, params=None):
    if not params:
        return script
    if "\n" in script.strip():
        raise ValueError("Provide multiline scripts verbatim without separate parameters")
    traditional = re.fullmatch(r"[GMT]\d+(\.\d+)?", script.strip(), re.IGNORECASE)
    args = []
    for key, value in params.items():
        if isinstance(value, bool):
            value = int(value)
        value = str(value)
        if "\n" in value or "\r" in value:
            raise ValueError("Use script for multiline input")
        if traditional:
            args.append(key.upper() + value)
        else:
            if any(c.isspace() for c in value) and not value.startswith(('"', "'")):
                value = '"' + value.replace('"', r"\"") + '"'
            args.append(f"{key.upper()}={value}")
    return " ".join([script, *args])


async def execute(p, script, params=None, wait_moves=False, verify=None, timeout=120, transport="ws"):
    text = render(script, params)
    if wait_moves:
        text += "\nM400"
    if transport == "ws":
        reply = await p.rpc("printer.gcode.script", {"script": text}, timeout=timeout)
    elif transport == "http":
        reply = {
            "result": await p.request(
                "/printer/gcode/script", "POST", body={"script": text}, timeout=timeout
            )
        }
    else:
        raise ValueError("Choose ws or http")
    # Moonraker documents "ok" for printer.gcode.script. An HTTP success
    # or a matching RPC id alone cannot establish script acknowledgement.
    if reply.get("result") != "ok":
        raise Failure("Unexpected script reply, outcome unknown after dispatch. No retry.")
    out = {
        **reply,
        "script_acknowledged": True,
        "script_processing": "Moonraker returned success for the script",
        "motion_barrier_acknowledged": wait_moves,
        "physical_completion": "Unverified. Notifications are concurrent broadcasts.",
    }
    if verify:
        try:
            out["observed_after"] = await p.query(verify)
        except Exception as e:
            out["verification_error"] = str(e)
    return out


async def control(p, action, params, timeout, wait_moves):
    if re.fullmatch(mms.COMMAND, action, re.I) and not action.startswith("_"):
        name = action.upper()
        if any(
            not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key) or re.search(r"[\r\n;#]", str(value))
            for key, value in params.items()
        ):
            raise ValueError("Use simple MMS parameter names and single-line values")
        if name not in (await catalog(p, True))["commands"]:
            raise Failure("MMS command not advertised. Inspect the installed controller before dispatch.")
        return await execute(p, name, params, timeout=timeout, wait_moves=wait_moves)
    if action in ROUTES:
        route = ROUTES[action]
        if action == "queue_delete":
            query = {k: ",".join(v) if isinstance(v, list) else v for k, v in params.items()}
            res = await p.request(route, "DELETE", params=query, timeout=timeout)
        else:
            res = await p.request(route, "POST", body=params, timeout=timeout)
        if action in ("restart", "firmware_restart", "service_restart", "reboot"):
            p.cache.clear()
        return {"acknowledged": True, "result": res, "physical_completion": "unverified"}
    if action == "home":
        axes = params.get("axes", "")
        if isinstance(axes, str):
            axes = list(axes.replace(" ", "").replace(",", ""))
        if any(str(a).upper() not in ("X", "Y", "Z") for a in axes):
            raise ValueError(
                "Use X, Y, Z or any combination for axis homing. Use gcode for custom routines."
            )
        script = ("G28 " + " ".join(axes).upper()).strip()
    elif action in ("move", "extrude"):
        coords = {k: v for k, v in params.items() if k.lower() in ("x", "y", "z", "e", "f")}
        if not coords:
            raise ValueError("Provide X/Y/Z/E in mm and optional F in mm/min")
        motion = render("G1", coords)
        mode = "G91\nM83" if params.get("relative", action == "extrude") else "G90\nM82"
        script = f"SAVE_GCODE_STATE NAME=fleet_move\n{mode}\n{motion}\nRESTORE_GCODE_STATE NAME=fleet_move"
    elif action == "heat":
        script = render("SET_HEATER_TEMPERATURE", params)
    elif action == "cool":
        script = "TURN_OFF_HEATERS"
    elif action in ("speed", "flow", "fan"):
        script = render({"speed": "M220", "flow": "M221", "fan": "M106"}[action], {"S": params["value"]})
    elif action == "tool":
        script = "T" + str(int(params["number"]))
    elif action in ("load", "unload"):
        objects = await p.objects(refresh=True)
        candidates = (
            ("MMU_LOAD", "MMU_UNLOAD")
            if "mmu" in objects
            else ("TOOL_LOAD", "TOOL_UNLOAD")
            if "AFC" in objects
            else ("LOAD_FILAMENT", "UNLOAD_FILAMENT")
        )
        name = candidates[int(action == "unload")]
        if name not in (await catalog(p, True))["commands"]:
            raise Failure(
                f"{name} not advertised. Inspect commands and use gcode for the target's routine."
            )
        script = render(name, params)
    else:
        cmd = {
            "mesh": "BED_MESH_CALIBRATE",
            "level": "QUAD_GANTRY_LEVEL",
            "offset": "SET_GCODE_OFFSET",
            "pid": "PID_CALIBRATE",
            "pressure": "SET_PRESSURE_ADVANCE",
            "shaper": "SET_INPUT_SHAPER",
            "led": "SET_LED",
            "exclude": "EXCLUDE_OBJECT",
            "motors_off": "M84",
            "resonance": "TEST_RESONANCES",
            "probe": "PROBE_CALIBRATE",
        }.get(action)
        if not cmd:
            raise ValueError("Unknown shortcut. Use gcode for arbitrary commands.")
        script = render(cmd, params)
    return await execute(p, script, timeout=timeout, wait_moves=wait_moves)
