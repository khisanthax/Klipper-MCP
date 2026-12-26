# Klipper MCP

**[Download Windows x64 installer](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/Klipper-MCP-1.0.0rc5-Windows-x64.exe)** · [Python wheel](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/klipper_fleet_mcp-1.0.0rc5-py3-none-any.whl) · [SHA-256 checksums](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/SHA256SUMS.txt)

[Windows setup and first printer](docs/QUICKSTART.md) · [Downloads](https://github.com/khisanthax/Klipper-MCP/releases) · [Native client checks](CAPABILITY_MATRIX.md#ai-client-compatibility) · [RC5 qualification](REVIEW_REPORT.md#28--regression-and-rc4-migration-readiness) · [RC4 upgrade and rollback](docs/MIGRATION.md#rc4-to-rc5)

[![Simulation and repository checks](https://github.com/khisanthax/Klipper-MCP/actions/workflows/test.yml/badge.svg)](https://github.com/khisanthax/Klipper-MCP/actions/workflows/test.yml)

Run one local MCP server for multiple Klipper printers. Your MCP client can inspect a loaded macro, trace its includes, compare printer settings, gather failure evidence, manage files and send commands through Moonraker. Optional SSH profiles cover host operations.

**[Release candidate 1.0.0-rc.5](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.5) · 18 tools.** The simulator exercises write paths. Previous field checks covered read operations. Physical-control acceptance remains open. This repository is independent of Klippy Assistant.

| Start here | Implementation | Review and release |
| --- | --- | --- |
| [Logbook](LOGBOOK.md) | [Capability matrix](CAPABILITY_MATRIX.md) | [Review report](REVIEW_REPORT.md) |
| [Roadmap](ROADMAP.md) | [Architecture](ARCHITECTURE.md) | [Test plan](TEST_PLAN.md) |
| [Agent instructions](AGENTS.md) | [Design decisions](DECISIONS.md) | [Known issues](KNOWN_ISSUES.md) |
| [Operator reference](docs/OPERATIONS.md) | [Third-party notices](THIRD_PARTY.md) | [Changelog](CHANGELOG.md) |

[Current issues](https://github.com/khisanthax/Klipper-MCP/issues) · [Milestones](https://github.com/khisanthax/Klipper-MCP/milestones) · [Releases](https://github.com/khisanthax/Klipper-MCP/releases)

[Install for your clients](#install-once-and-select-your-clients) · [AI compatibility](CAPABILITY_MATRIX.md#ai-client-compatibility) · [Configuration paths](docs/CLIENTS.md#where-settings-live)

## Choose an installation

- **Windows x64** — the [illustrated guide](docs/QUICKSTART.md) covers the offline installer and graphical printer editor. Python and Tk are included.
- **Linux, macOS or Windows with uv** — use [the wheel or uvx](docs/DISTRIBUTION.md). Download from this repository. No PyPI upload has been made.
- **Existing deployments** — [rehearse the migration](docs/MIGRATION.md) before changing an active client.
- **Contributors** — follow the source checkout steps below. [Licensing options](docs/LICENSING.md) await an owner decision.

## Try two simulated printers

Use Python 3.13. Run the following from a terminal. The demo starts an isolated stdio MCP process, loads temporary profiles for two loopback printers, lists the tools and queries both printers. No credentials, real printer, AI session or network service are needed for the demo after dependencies are installed.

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

## Install once and select your clients

Run `python install.py` in the checkout, or `.\install.ps1` on Windows. The installer prepares the environment, detects available apps and lets you choose **Codex, Claude Desktop, Claude Code, Gemini CLI, GitHub Copilot CLI, VS Code with Copilot, Cursor, Windsurf** or another compatible JSON client. Select the shared printer profile file. Choose **Register**, review the destinations and restart the selected clients. **Update** and **Remove** operate independently on selected registrations. Settings backups stay local.

Read [graphical and command-line instructions](docs/CLIENTS.md) and the [AI compatibility matrix](CAPABILITY_MATRIX.md#ai-client-compatibility). Client checks range from verified tool calls to theoretical compatibility. [ChatGPT via Secure MCP Tunnel](docs/CLIENTS.md#chatgpt-is-optional) is a separate, untested option.

Start a new session. Ask “What are my printers doing?” or “Find the loaded PAUSE macro on bench and show the files that define it.” For Codex, use the environment's Python to run `python scripts/codex_smoke.py`. This opens an ephemeral thread and invokes live status. SSH is exercised only if you provide `--ssh-profile NAME`.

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

Keep profiles and backups outside Git. Close clients, run `git pull --ff-only` and `python install.py --skip-register`, then restart clients. See [recovery and relocation](docs/CLIENTS.md) before moving or removing a checkout.

If startup fails, verify the absolute interpreter path, run `python -m pip check` in the virtual environment and try the demo. If only one printer is unavailable, check its profile URL, access policy, service state and route. No troubleshooting step requires a printer restart by default.

## Public review and licensing

The public history starts from a reviewed source snapshot. Deployment history, machine inventories, backups, logs, camera frames and local configurations are excluded. Read the [latest logbook entry](LOGBOOK.md) and [review evidence](REVIEW_REPORT.md) before drawing conclusions about hardware support. The owner has not selected a project license. [Third-party notices](THIRD_PARTY.md) describe dependency provenance.

## Native BTT MMS for ViViD

The [development version](docs/OPERATIONS.md#btt-mms-and-vivid) adds slot and sensor readings, tool mapping, recovery, buffer, cutter and dryer diagnostics, plus command discovery and dispatch through existing tools. The RC5 download predates this work.
