# Capability matrix

[Tool reference](docs/OPERATIONS.md) · [Klipper command catalog](docs/klipper.json) · [Moonraker API catalog](docs/moonraker.json) · [Evidence and defects](REVIEW_REPORT.md)

**Evidence key.** Implemented means a code path exists. Simulated means this class of behavior was exercised against a test double or loopback server. Field read means an earlier local run observed data on real equipment. Public simulation is repeatable without hardware. Hardware writes, individual extension behavior and causal accuracy are unverified unless specifically recorded. Planned items have no adapter.

## RC6 qualification

The [RC6 preview](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.6) passed [Windows setup and rollback](REVIEW_REPORT.md#38--rc6-independent-windows-checks) and [read-only qualification](REVIEW_REPORT.md#40--rc6-deployment). Native MMS status, raw comparisons, grouped commands, inspection and incident evidence passed on one controller. Physical tests are separate. RC5 remains a recovery option.

## RC5 qualification

[Pass 33](REVIEW_REPORT.md#33--operational-baseline) verified persistent Codex guidance through a fresh read-only session. Runtime evidence comes from the earlier live checks.

[Active deployment](REVIEW_REPORT.md#31--fleet-regression-and-performance) verified 15 live read interfaces and three simulated operations. [Two new Codex processes](REVIEW_REPORT.md#32--independent-launch-and-recovery-review) each discovered 18 tools and reached five controllers through the saved registration.

RC5 packages the [incident reporting and discovery corrections](REVIEW_REPORT.md#25--critical-review). The [Windows upgrade rehearsal](TEST_PLAN.md#windows-upgrade-rehearsal) checks the previous version and rollback. The [packaged server](REVIEW_REPORT.md#28--regression-and-rc4-migration-readiness) passed 15 live read interfaces, three simulated operations, five-profile checks and recovery of three previously omitted job IDs. Native evidence below applies to the specific builds tested. A package update alone grants no additional client or hardware qualification.

## Operational evidence

[All 18 interfaces and evidence by tool](docs/OPERATIONAL_QUALIFICATION.md#what-passed) · [Timing, requests and token estimates](docs/OPERATIONAL_QUALIFICATION.md#cost-and-consistency) · [Recovery and external gates](docs/OPERATIONAL_QUALIFICATION.md#recovery-and-remaining-gates)

[Pass 24](REVIEW_REPORT.md#24--operational-adoption) exercised 15 tool interfaces through the installed server on real profiles, including eight image decodes, four configured host and archive routes and both MMU families. Three further interfaces used [isolated simulation](TEST_PLAN.md#operational-regression). Discovery alone counts separately. [Pass 25](REVIEW_REPORT.md#25--critical-review) corrects partial discovery and diagnostic windows in source. Installed RC4 needs the [time filter workaround](docs/OPERATIONS.md#short-incident-windows).

## AI client compatibility

[Release candidate 1.0.0-rc.5](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.5) · [Windows, macOS and Ubuntu results](https://github.com/khisanthax/Klipper-MCP/actions/runs/49035841470) · [Audit](REVIEW_REPORT.md#28--regression-and-rc4-migration-readiness)

[Installer and client paths](docs/CLIENTS.md) · [Native qualification backlog](https://github.com/khisanthax/Klipper-MCP/issues/10)

**Verified** applies only to the step shown. **Theoretical** means the configuration or transport is plausible but a native end-to-end result is missing. **Unsupported** means this distribution offers no such connection. Each of the nine local settings recipes passed SDK discovery of 18 tools and an actual `fleet_status` call against two loopback fixtures. Those SDK tests launch the generated command, arguments and environment directly. They do not exercise proprietary client behavior. Native checks below used isolated Windows settings on 2026-12-12.

| Client | Verified natively | Remaining compatibility |
| --- | --- | --- |
| Codex CLI 0.177.3 app-server | Isolated RC5 native discovery, status invocation for both fixtures and removal passed. Two new Windows sessions launched the installed RC4 executable and script with saved settings. Each discovered 18 tools, read all five live profiles and listed the expected local backup IDs. [Field audit](REVIEW_REPORT.md#23--rc4-post-installation-field-audit). | Other versions and app surfaces need checks. |
| Claude Desktop | Settings lifecycle only, via fixtures | Theoretical native discovery and calls. No native desktop session tested. |
| Claude Code 2.1.346 | Native status discovery and invocation against both fixtures. | Test provider, isolated home and status permission only. |
| Gemini CLI 0.73.0 | Native discovery and status invocation on both fixtures. | Explicit trust for fixture server. Removal verified using the native list. |
| GitHub Copilot CLI 1.0.125 | Offline provider mode exposed and invoked the status tool on both fixtures. | No GitHub-hosted model or desktop qualification. |
| VS Code 1.139.0 on Windows | Native editor listed the global entry. Start Server exposed 18 tools. The editor tool API invoked `fleet_status` against both fixtures. Zero matching tools or requests after removal and restart. | Copilot Chat extension absent in the isolated session. Chat, sign-in and managed policies unverified. |
| Cursor 3.21.18 on Windows | RC4 native stdio discovery produced 18 schemas, including `fleet_status`. Entry and tested status file absent after removal and restart. | Signed-out editor exposed zero callable tools via the extension API and sent no requests. Native invocation and any other caches remain unverified. |
| Windsurf | Legacy settings tested with fixtures. | Theoretical. Confirm file location for the installed release. |
| MCP Inspector CLI 2.13.0 using Other JSON | Listed 18 tools in strict mode without warnings and called `fleet_status`. Both expected jobs returned. | Other `mcpServers` clients are theoretical until individually tested. |
| ChatGPT direct local stdio | None | Unsupported by this installer. No ChatGPT desktop-file registration. |
| ChatGPT via Secure MCP Tunnel | [Transport research only](docs/CLIENTS.md#chatgpt-is-optional) | Theoretical, optional. No credentials, connection or tunnel created. |
| HTTP-only clients without a bridge | None | Unsupported. This server exposes stdio. |

Pass 12 used actual Windows CLI processes with temporary user settings at the paths in the client guide. The Claude, Gemini and Copilot test providers returned a synthetic request for the advertised tool and received both fixture results. Codex used direct app-server calls. This tests the client protocol rather than cloud inference.

After the single-entry TOML fix, Codex, Claude Code, Gemini CLI and Copilot CLI each reported the registration absent after removal in an isolated home. A credential-free installation also verified that removing Cursor and Windsurf left the other registrations intact.

The installed Windows RC4 runtime also passed discovery, invocation and removal in Codex, Claude Code, Gemini CLI and Copilot CLI. Each actual CLI reached both synthetic printers. The last three used deterministic local provider responses. See [native checks](TEST_PLAN.md#native-windows-hosts).

[Migration](docs/MIGRATION.md) preserved 18 tool argument sets, commands and macro names on five profiles. Objects, selected macro bodies, controllers, backup IDs and four archive reads matched. After the earlier rehearsal the owner authorized the switch. [Pass 23](REVIEW_REPORT.md#23--rc4-post-installation-field-audit) confirmed the installed RC4 server in two fresh sessions. Existing sessions can keep the earlier process.

## Printer and command coverage

| Capability | Tool and inputs | Returned information | Dependency | Evidence and limit |
| --- | --- | --- | --- | --- |
| Fleet availability, active job, layer, object, progress, ETA, heaters and messages | fleet_status, optional printer and detail | Per-profile status or error, linear ETA for active jobs | Klippy and status objects | Field read and simulation. Progress can be approximate. |
| Software, components, installed extensions, services, roots and warnings | discover overview, refresh | Versions, active components, counts and errors | Server info, machine, update manager | Field read. Installed packages alone do not determine the controller. |
| Objects and field names | discover objects or fields, search, offset, limit | Names and current field identifiers | Live object registry | Field read and simulation. Empty objects can be valid. |
| Arbitrary telemetry including runtime variables | query_objects, object to fields map, watch_seconds | Batched state or initial state and updates | HTTP or scoped WebSocket subscription | Field read and simulation. Unknown fields may be omitted. |
| MCU, CAN, steppers, CPU, memory, storage, temperatures and fans | query_objects, detailed fleet_status, moonraker machine methods | Hardware statistics and state | Corresponding configured modules and host services | Field reads on available devices. Exact fields vary. |
| Bed leveling, probe, homing, endstops and Z offset | bed_mesh, query_objects, moonraker | Height extrema, spread, row and column means, probe and motion state | Active samples or saved profile | Simulated and field read. A response without samples cannot diagnose a bed. |
| Speed, flow, velocity, pressure advance and input shaping | query_objects and control | Current settings or command result | Klipper handlers and objects | Reads observed. Adjustments simulated. |
| Command and macro discovery | discover commands, macros or upstream, search and refresh | Names from registry, help and loaded config, plus advisory reference | gcode.commands, help, configfile | Simulation and field read. Simulated absent, partial and split-query registries, including an object-only macro when all other sources are populated. Inspect coverage and signature_source. |
| Macro dependencies, defaults and runtime variables | inspect_command, name, locate | Body, inferred parameters, references, callers, state and source locations | Loaded sections and disk access | Simulation and field read. Dynamic Jinja calls can evade literal analysis. |
| Standard, extended, extension-specific and multiline G-code | gcode, script, params, verify, wait_moves | Acknowledgement, WebSocket events, optional motion barrier and post-query | Target accepts the script | Simulated. Unknown names are forwarded. Physical completion is separate. |
| Job start, pause, resume, cancel, immediate emergency stop | control, action and native params | Endpoint acknowledgement | Printer and job state | Simulated. Emergency stop uses the dedicated native endpoint. |
| Movement, homing, extrusion, retraction, motors, heating, cooling, lighting, fan and tool selection | control shortcuts or gcode | Script acknowledgement and events | Mechanics, firmware and active modules | Simulated, no physical acceptance. |
| Mesh, gantry, probe, PID, resonance, object exclusion | control or gcode with native fields | Command response and optional telemetry | Module and calibration prerequisites | Simulated routing. Calibration quality untested. |

## Filament and accessories

| Family | Discovery and observation | Actions | Evidence and limitations |
| --- | --- | --- | --- |
| Happy Hare | filament, mmu, gate_status, ttg_map, loaded state, endless-spool settings and sensors | Advertised MMU commands through gcode, load, unload, tool | Field observations and simulated selection. Exact arguments depend on installed handlers. |
| AFC and ViViD | AFC lanes, mappings, prep, load, hub, buffer, tool_loaded, bypass and feed path | Controller commands and tool shortcuts | Field reads and simulated calls. Inventory assignment is independent of feed evidence. |
| Custom MMU, tool changers, cutters, servos, lights, purge and runout | Discover their objects, macro graphs, sections and runtime fields | Native commands or macros | Generic paths implemented. No universal hardware semantics or per-device acceptance. |
| Spoolman | Native status and active spool when available | Explicit Moonraker integration methods and proxy | Read evidence. No automatic assignment or inventory migration. Writes unverified. |
| Webcams, snapshots, power and sensors | discover overview, snapshot by camera, device API | Native methods and power shortcut | Snapshot reads observed historically. Named source isolation, empty body, timeout and recovery simulated. Service recovery tests recorded in [#4](https://github.com/khisanthax/Klipper-MCP/issues/4). Power simulated. |
| Other printer families | Future Bambu Lab, AMS, Bambuddy and Elegoo research | None | Planned investigations only. |

## Configuration, files and administration

| Capability | Inputs and execution | Result | Evidence and limits |
| --- | --- | --- | --- |
| Hierarchy, conflict review and syntax | configuration inspect or check with optional proposed text | Include tree, repeated options, globs, missing references, loaded warnings | Field read and simulation. Static analysis cannot certify firmware compatibility. |
| Comparison and history | compare, compare_loaded, other_printer, paths, search, history | Unified diff or Git log from configured SSH host | Field comparisons and simulated routing. History needs an external repository. |
| Create, edit and verify macros or config | configuration write, text and optional expected_sha256, explicit restart and verify | Local original, disk hash, ready state and exact setting comparisons | Simulated writes. Restart and live activation untested. |
| Capture and restore | backup_config, optional all_files, configuration restore with backup_id | Hash-indexed files, failures and remaining paths | Local captures from field reads, simulated restore. Shared edit lock and stale hash rejection simulated. No atomic multi-file transaction. |
| Files, directories, uploads, downloads, search, metadata and thumbnails | file_manager with root-prefixed path and operation | Lines, descriptors, binary transfer or native response | Field reads and simulated transfers. Some operations have routing coverage only. |
| Queues, history, database and updates | control shortcuts, history, moonraker HTTP or RPC | Jobs, counts, management results | Field reads and synthetic requests. No live update, destructive operation or inventory write tested. |
| Service, firmware, power and host administration | control or host_command through configured route | Acknowledgement or exit code, stdout and stderr | SSH reads observed previously. Mutations simulated or untested. |
| Diagnostics | diagnose by topic, logs by source, regex, Unix time and byte window | Job, macro, sensor and configuration evidence, time-ordered matches, leads | Historical reads and [168 synthetic cases](REVIEW_REPORT.md#19--diagnostic-evidence). The later review caught 20 of 24 positives and returned 1 false positive in 24 negatives. No field accuracy claim. |
| Failure and trend analysis | trends by source, limit and time | Durations, outcomes and explicit tool-change error counts | Simulated and field read. Repeated lines can describe one event. |

## Recovery qualification

[Loopback testing](TEST_PLAN.md#diagnostic-and-recovery-regression) covers interrupted HTTP responses, bad JSON, unusable status, a failing fallback and pending requests during profile replacement. Malformed script acknowledgements and socket loss remain uncertain. No automatic write replay. An empty status cannot establish readiness. Setup now gives specific connection guidance and rejects malformed shared files before editing a client. [The installed Windows test](REVIEW_REPORT.md#22--rc4-qualification) covered 15,000 calls and 750 next-call recoveries. Multi-day and physical results remain unverified.

## Public verification

An isolated SDK subprocess checked 18 discoverable tools and two synthetic profiles. The regression suite checks the operator table against the registered names. The HTTP, socket and command simulators cover request formation, component-dependent telemetry and disconnect handling. See the [review evidence](REVIEW_REPORT.md) for the exact run and skip counts.

## Catalog boundaries

The advisory Klipper index has **210 command records**. The Moonraker index has **186 entries**, including 26 events. These are reference counts, not a promise that any device implements every method. Each API entry records its group, method or route, parameter hints, result hints, implementation path and origin.

| Moonraker group | Records | Execution |
| --- | ---: | --- |
| Printer, server | 14 + 8 | Native and generic calls, object subscription |
| Files, database | 16 + 13 | HTTP files, native methods and JSON-RPC |
| Machine, authorization | 13 + 12 | Service and native administration under existing credentials |
| Devices, integrations | 18 + 21 | Optional sensors, power, spool management and integrations |
| History, queue | 5 + 6 | Queries, management and queue shortcuts |
| Updates, announcements | 10 + 6 | Component-dependent native methods |
| Webcams, timelapse | 5 + 5 | Snapshot and native routes |
| Extensions, compatibility, zeroconf | 4 + 3 + 1 | Method- and transport-dependent |
| Notifications | 26 | Bounded WebSocket observation, no permanent listener |

For a machine-specific inventory, follow [the test plan](TEST_PLAN.md). Local evidence includes live configuration identifiers and must stay private. The public matrix describes common functionality and evidence quality without reconstructing any personal setup.

## Native BTT MMS and ViViD

[RC6](docs/OPERATIONS.md#btt-mms-and-vivid) extends filament, diagnose, discover and control within the same 18 interfaces. Read-only object and command discovery informed the schema. Slot comparisons, command discovery and diagnostics also passed live reads. Command dispatch used simulated responses only. Firmware variants, sensor polarity, RFID operations, motion, dryer and recovery acceptance remain open under [#3](https://github.com/khisanthax/Klipper-MCP/issues/3).
