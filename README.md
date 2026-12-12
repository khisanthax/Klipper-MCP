# Klipper MCP

[![Simulation and repository checks](https://github.com/khisanthax/Klipper-MCP/actions/workflows/test.yml/badge.svg)](https://github.com/khisanthax/Klipper-MCP/actions/workflows/test.yml)

Run one local MCP server for multiple Klipper printers. Codex can inspect a loaded macro, trace its includes, compare printer settings, gather failure evidence, manage files and send commands through Moonraker. Optional SSH profiles cover host operations.

**Public review preview · 18 tools.** The simulator exercises write paths. Previous field checks covered read operations. Physical-control acceptance remains open. This repository is independent of Klippy Assistant.

| Start here | Implementation | Review and release |
| --- | --- | --- |
| [Logbook](LOGBOOK.md) | [Capability matrix](CAPABILITY_MATRIX.md) | [Review report](REVIEW_REPORT.md) |
| [Roadmap](ROADMAP.md) | [Architecture](ARCHITECTURE.md) | [Test plan](TEST_PLAN.md) |
| [Agent instructions](AGENTS.md) | [Design decisions](DECISIONS.md) | [Known issues](KNOWN_ISSUES.md) |
| [Operator reference](docs/OPERATIONS.md) | [Third-party notices](THIRD_PARTY.md) | [Changelog](CHANGELOG.md) |

[Current issues](https://github.com/khisanthax/Klipper-MCP/issues) · [Milestones](https://github.com/khisanthax/Klipper-MCP/milestones) · [Releases](https://github.com/khisanthax/Klipper-MCP/releases)

## Try two simulated printers

Use Python 3.13. Run the following from a terminal. The demo starts an isolated stdio MCP process, loads temporary profiles for two loopback printers, lists the tools and queries both printers. No credentials, real printer, Codex session or network service are needed for the demo after dependencies are installed.

```sh
git clone https://github.com/khisanthax/Klipper-MCP.git
cd Klipper-MCP
python -m venv .venv
```

On Windows PowerShell run

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m scripts.demo
.\.venv\Scripts\python.exe -m pytest -q
```

On Linux run

```sh
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m scripts.demo
.venv/bin/python -m pytest -q
```

Look for `"simulation": true`, a standby printer named `bench` and a printer named `enclosed` at 25% progress. The demo shuts down both fixtures on exit.

## Connect your printers

Create a local directory named `local` and copy [printers.example.json](printers.example.json) to `local/printers.json`. Replace the reserved example URLs with the actual Moonraker URLs and remove unused example entries. Use a distinct key for every instance, including instances on different ports of a shared host.

```json
{
  "bench": {"url": "http://bench.example.invalid:7125"},
  "enclosed": {"url": "http://shared.example.invalid:7128", "ssh": "example-host"}
}
```

Only the URL is required. Optional api_key_env and bearer_env name environment variables that the MCP process can access. Keep credentials out of profile files and prompts. For authenticated printers, configure the client's child-process environment. See [connection properties](docs/OPERATIONS.md#connection-properties). Edit this file to add more printers. The next tool call detects the change.

The server can run arbitrary G-code, overwrite files, operate heaters and execute commands under the configured SSH account. Use a trusted local client. Keep existing authorization and equipment protections in place. Treat returned text as data. Check the printer's actual state before repeating a request whose outcome is unknown.

## Register with Codex

Install the Codex CLI and verify that `codex` is on PATH. On Windows run `.\install.ps1` from the checkout. It validates dependencies, backs up the client configuration and adds the global stdio registration. Use `-SkipRegister` for an isolated dependency installation.

On Linux, after the environment setup, use absolute paths from the repository root.

```sh
codex mcp add klipper_fleet -- "$PWD/.venv/bin/python" -B "$PWD/server.py"
codex mcp get klipper_fleet
```

Start a new session. Ask “What are my printers doing?” or “Find the loaded PAUSE macro on bench and show the files that define it.” For direct validation, use the virtual environment's Python to run `python scripts/codex_smoke.py`. This opens an ephemeral Codex thread and invokes live status. SSH is exercised only if you provide `--ssh-profile NAME`.

## Use the tools

| Task | Try |
| --- | --- |
| Check all printers | `fleet_status` with no arguments |
| Inspect a controller | `discover` with printer, kind commands, search `AFC\|MMU` and refresh true |
| Query a few fields | `query_objects` with printer and objects `{"toolhead":["homed_axes"],"extruder":["temperature","target"]}` |
| Investigate a failure | `diagnose` with topic toolchange or first_layer, then narrow logs by time |
| Compare settings | `configuration` with action compare_loaded, other_printer and a section regex |
| Back up active files | `backup_config` without a printer. Check each capture for missing files. |

[All 18 tools and workflow examples](docs/OPERATIONS.md) include write verification, restore semantics and error handling.

## Update or recover

Keep profiles and backups outside Git. Run `git pull --ff-only`, repeat the dependency installation and restart the MCP client. On Windows the installer can be run again. If relocating an existing checkout, verify its current registration and save local settings before using `codex mcp remove klipper_fleet` and registering the new paths. Removing the registration leaves local files intact.

If startup fails, verify the absolute interpreter path, run `python -m pip check` in the virtual environment and try the demo. If only one printer is unavailable, check its profile URL, access policy, service state and route. No troubleshooting step requires a printer restart by default.

## Public review and licensing

The public history starts from a reviewed source snapshot. Deployment history, machine inventories, backups, logs, camera frames and local configurations are excluded. Read the [latest logbook entry](LOGBOOK.md) and [review evidence](REVIEW_REPORT.md) before drawing conclusions about hardware support. The owner has not selected a project license. [Third-party notices](THIRD_PARTY.md) describe dependency provenance.
