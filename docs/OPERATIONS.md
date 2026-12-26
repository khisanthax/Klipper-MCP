# Operator reference

## Tools

| Tool | Main inputs | Output and scope |
| --- | --- | --- |
| fleet_status | Optional printer, detail | Live fleet or one printer, job, layers, current object, progress, temperatures, messages and linear ETA. Detail includes motion and host data. |
| discover | printer, kind, search, offset, limit, refresh, detail | Overview, commands, macros, objects, fields, sections, API or upstream reference. Search is a case-insensitive regular expression. |
| inspect_command | printer, name, locate, refresh | Description, loaded macro body, template defaults, direct graph, reverse references, runtime variables, optional disk locations. |
| query_objects | printer, objects, watch_seconds | One batched live query or a bounded WebSocket subscription with initial state and changes. |
| filament | printer, detail | Lane and gate evidence, mapping, active path, live sensors and native Spoolman state. |
| diagnose | printer, topic, detail, since, before | Correlates evidence including console, logs, jobs, sensors, configuration and timestamped matches. |
| logs | printer, source, pattern, component, severity, since, before, window, offset, limit | Newest matches in a bounded sample. |
| history | printer, limit, offset, since, before | Per-job duration, state, filament use and optional additional data with counts. |
| trends | printer, source, limit, since, before, window | Job outcomes by filename and error lines that explicitly identify a tool-change number. |
| bed_mesh | printer, optional profile, detail | Active or saved matrix statistics in mm. Min and max are triples of height, column and row. |
| snapshot | printer, optional camera | MCP image for a named webcam or first enabled source. |
| configuration | printer, action and relevant paths or maps | Disk hierarchy and static checks, loaded values, file or section differences, archive history, verified updates, backup list, restore and loaded-state verification. |
| backup_config | Optional printer, all_files | Independent local captures of each active tree, or all files listed in the config root. |
| file_manager | printer, action, path, destination, local_path, text or base64_data | List, search, read, upload, download, metadata, thumbnails, diff, move, copy, mkdir, rmdir or delete. |
| gcode | printer, script, params, wait_moves, verify, timeout, transport | Arbitrary script or macro execution, WebSocket broadcasts, optional motion barrier and fresh observations. |
| control | printer, action, params, timeout, wait_moves | Named shortcuts for printing, hardware, calibration, filament, services, queue, power and host operations. |
| moonraker | printer, endpoint, method, params, body, timeout, watch_seconds, follow_method, follow_params | General HTTP JSON endpoint or WebSocket RPC with optional same-connection follow-up. |
| host_command | printer, command, timeout | Existing batch-mode SSH route. Returns exit code, stdout and stderr. |

## Connection properties

Only `url` is essential. Profile names use letters, numbers, underscores and dashes. A URL may include a reverse-proxy path. `ssh` names an existing SSH alias or login destination. `via` means execute the second SSH client on that host, using its existing key and known hosts. `api_key_env` and `bearer_env` name local environment variables. `web_ui` supplies an origin for relative snapshots. `cameras` is an optional array of objects with name and snapshot_url, checked before Moonraker's entries. `config_entry` sets the fallback relative config path if Klippy is disconnected. `history` names a directory inside a Git mirror. The optional history_host selects another profile for SSH. Set history_repo to the absolute path of the Git checkout on that host. The defaults are the current printer and its SSH working directory. `recorder` names the optional sensor JSONL file. The optional journal_sudo flag uses existing noninteractive sudo only for the fixed journal read on a host that already permits it. `moonraker_dir` sets the remote source tree for optional handler inspection. To use a separate profiles file set KLIPPER_PROFILES in the server environment.

## Read workflows

1. Run fleet_status. Use detailed status on a single machine when the summary omits a field. The ETA assumes constant progress per second and can differ from slicer estimates.
2. Use discover with kind fields and a search such as `mcu|canbus|probe|stepper|temperature|fan`. Query one or many objects in a map such as `{"toolhead":["homed_axes","position"],"gcode_move":null,"mcu":null}`. Null requests all fields. Hosts may omit unknown fields. Use `watch_seconds` for a live observation window.
3. Use diagnose with toolchange, first_layer, communications, thermal, general, services or a regular expression. On hosts with a recorder, include its evidence. Check timestamps and compare controller state against sensor transitions. A gate assignment can exist with no physical filament. AFC prep, load and tool_loaded describe distinct points. Happy Hare gate_status is controller-reported availability. Negative values can be unknown. Confirm selection and feed separately.
4. Log sources include console, klippy, moonraker, journal, recorder and other filenames under logs. Since is inclusive and before exclusive in Unix seconds. Window controls bytes from the tail of a file. Filter expressions are case insensitive. Untimed lines are excluded when a time bound is present. Unzoned ISO dates are assumed UTC. Use the full file or journal when clock alignment matters. Current sensors cannot identify a past cause alone.
5. Use history, trends and configuration history to compare good and failed jobs. Correlate service start times and software versions via discover overview, machine system_info, update status with refresh disabled and SSH Git history when available. Trends counts explicit error-line matches only. Logs can roll over and multiple lines can represent one incident.

### Choose the smallest relevant read

Use a single compact `fleet_status` for a fleet question. For one target supply its profile name. Check errors on each result. Use `filament` for a lane or spool question. Inspect a known command directly and use filtered `discover` for an unknown name. Add `locate` only when the file location matters. Use `configuration` with `compare_loaded` for active settings, `backups` for saved IDs and `history` for archive revisions. Prefer configured routes through `host_command` when a host read is necessary. See [measured costs](OPERATIONAL_QUALIFICATION.md#cost-and-consistency).

### Short incident windows

Choose a job from `history` first. Native Moonraker filtering requires a start later than `since` and an end earlier than `before`. **On installed RC4**, `diagnose` and `trends` inherit those filters. For a long print, set `since` one second before the job started and `before` just after its recorded end. Narrow `logs` separately if needed. An interrupted job can lack an end time. Do not invent one.

**On RC5**, `diagnose` and `trends` include outcomes in `[since, before)` using one bounded page. With no upper bound, a job without an end can qualify by its start. Check `examined` and `invalid_times`. Use `history` with pagination for a larger sample. Time-filtered logs report `excluded_untimed` across the scanned rows before text filtering. An empty window does not rule out a fault.

## Configuration workflow

Use config-relative paths for configuration and root-prefixed paths for file_manager. Inspect includes with configuration inspect. Use loaded with a section regex to read effective definitions. Use compare for disk files and compare_loaded with other_printer and search to compare live sections. A filename match under a disabled directory does not establish an active controller.

1. Read the file through file_manager. Capture its SHA-256 and all relevant lines. Use backup_config for the active tree or all_files for the listed root. A capture folder contains an index from relative paths to SHA-256 blobs. Review failed and complete before using a backup.
2. Run configuration check with the target path and full proposed text. It checks include order, glob matches, cycles, parser errors and repeated options. Empty wildcard matches are advisory. Review the SAVE_CONFIG block separately. Static checks cannot perform MCU or loaded-module validation.
3. Run configuration write with full text and optionally expected_sha256 from the read, or missing for a new file. The server captures an existing original and verifies the upload by reading the resulting bytes. A new macro file also needs an active include. Avoid editing a shared symlink unintentionally.
4. Use the appropriate explicit restart only when the change requires it. Verify with configuration verify, an expected map like `{"printer":{"max_velocity":"250"}}` and wait_seconds. Verification checks ready state and exact loaded option strings. Inspect warnings and re-run discovery with refresh. Check runtime behavior separately.
5. To recover, use configuration backups, then restore with backup_id and optional single path. The server checks every selected blob first, saves existing originals and stops at the first error. It reports remaining files and leaves unrelated new files intact. Restore is sequential. It cannot atomically roll back another writer or automatically reverse file creation. The sanitized mirror is for history, never an automatic restore source.

## Commands and administration

Use gcode for a verbatim multiline script or one command plus parameters. For traditional G-code, X and F become axis and feed words. Extended parameters become KEY=value. Use the raw script form for unusual quoting or command-specific syntax. An advertised command list never gates submission. The printer determines whether a command is valid. A successful script response confirms script processing. M400 waits for queued motion. Neither proves a part printed, a load succeeded, a delayed macro completed or a target temperature stabilized. Check verify or query_objects afterward. Broadcasts can originate from another client.

Use control emergency_stop for immediate stop via the dedicated Moonraker route. Print actions include start with filename, pause, resume and cancel. Queue actions are queue_add with filenames, queue_delete with job_ids, queue_start, queue_pause and queue_jump. Native parameters pass through. Power takes device and action. Service actions use service_start, service_stop or service_restart with service. Restart, firmware_restart, reboot and shutdown have different scopes. Check the target instance on shared hosts.

Home accepts axes. Move uses X, Y, Z, E and optional F in mm/min, absolute by default. Extrude uses E and F and defaults to relative. Negative E retracts. Both wrap a move in saved G-code state. If a script fails midway, inspect motion modes before continuing. Heat uses heater and target. Fan uses value 0–255. Flow and speed use percentages. Tool uses number. Load and unload select an advertised routine by controller. Pass the native parameters for mesh, level, probe, pid, resonance, offset, pressure, shaper, led and exclude. Use gcode for other routines, including hardware-specific cutters, gates, purges, calibration and recovery.

For HTTP use a path beginning with / and an explicit method, query parameters and JSON body. For RPC use the dotted method and params. Follow_method shares that socket, useful after identification. Watch_seconds keeps it open for notifications. Administration, database mutations, supported updates, Spoolman proxy, cameras and extension calls use these same interfaces. Use discover api for the catalog. Some methods are available only to a specific connection type or an installed optional component.

For large binary files use an absolute local_path. A download to an existing local file replaces it. Thumbnails returns descriptors, then download the indicated path. Both file transfers are buffered in memory. Config uploads use the verified writer. Direct delete, move, copy, raw Moonraker and SSH operations retain native semantics and do not use the config writer. Keep sensitive output local. Never paste raw profile contents, credentials, access responses, private logs or arbitrary configuration into a report.

## When a read fails

- Check `query_error` for the original status failure and `error` for a failed fallback. A later successful fresh status is a new observation. Never replay a write to see whether a connection has recovered.
- For a named camera, a registry failure can prevent discovering a remote entry. An explicitly configured source is checked directly. A 502 or 503 is an HTTP response from that path. A timeout leaves the cause unresolved. Empty images fail even with a successful status code. Request a known alternate by name if appropriate. The server never substitutes a different view for the requested one. An image response alone cannot prove freshness.
- A missing credential blocks that profile. Correct the variable in the client environment, restart that client and read status again. Keep secrets out of chat. Examine surrounding log lines before treating a keyword as evidence of a fault. A configured timeout can appear in the same search as a real timeout.

## Checking a suspected failure

Start with the time of the event and the relevant printer. Ask for `diagnose` with a topic such as `toolchange` or `communications` and a bounded interval. Read the source, time and surrounding lines using `logs`. If the summary is empty, search the original terms in the relevant log or console. A missing lead cannot rule out a fault. Check the history record and the current controller state separately. One incident may appear in several sources.

For example, an AFC lane index of zero can accompany a real jam. A zero error counter is routine. An upload failure is not evidence of filament loading. Klipper connection loss can affect several subsystems. Happy Hare gate assignment alone cannot establish whether filament moved. Keep the [Klipper communication notes](https://www.klipper3d.org/FAQ.html), [AFC project](https://github.com/AFCProject/AFC-Klipper-Add-On) and [Happy Hare operating sequence](https://github.com/moggieuk/Happy-Hare/wiki/Basic-Operation) separate when comparing evidence.

If a script returns an unexpected response, preserve the original result and check printer state before deciding what to do next. The server makes no automatic retry. A changed profile can require a new read on the replacement connection.

## BTT MMS and ViViD

Development source after RC5. Start with `filament` for the target. The server recognizes native `mms` and numbered `mms slot` objects independently of AFC and Happy Hare. An AFC ViViD remains an AFC unit. When both stacks expose status, look for the additional `mms` entry.

| Question | Read path |
| --- | --- |
| Which slot has filament? | Compare `lanes` in numeric order with inlet, gate, runout and outlet readings. Compare `selection` with the exit sensor and `feed_evidence`. Retain unknown readings. Spool IDs, numeric mapping and intended swap destinations describe assignments. |
| Why is the change paused? | Check `attention`, `recovery`, `finish`, `cutter` and `purge`. Compare the physical slot reported by recovery with the commanded target. Check buffer warnings and selector and drive activity. These flags can occur during normal transitions. |
| What happened earlier? | Use `history` to bound a job and `diagnose(topic="mms", since=..., before=...)` for MMS, ViViD and RFID evidence plus general errors. Use `toolchange` for wider path context. Current readings describe the observation time. |
| Is drying active? | Read `dryer` and `telemetry`. Compare target, power, independent temperature and humidity channels, fan and MCU readings where exposed. Missing telemetry is unknown. |
| Which features are available? | `filament(detail=true)` includes raw objects and `mms_commands` with section names, command groups, catalog time and source availability. A configured RFID section and an advertised RFID read command each provide different evidence. Neither confirms a readable tag. |

Use `discover(kind="commands", search="^_?(MMS|VIVID)", refresh=true)` after software changes. Follow result offsets. Inspect a specific handler with `inspect_command(name="MMS_LOAD_SLOT")`. Check the loaded template or installed handler when arguments are unknown. Internal helpers and numeric aliases can vary by firmware.

For an explicitly requested action use `control` with the exact advertised public name as `action` and its native arguments in `params`. For example a **simulated** request is `{"printer":"bench","action":"MMS_LOAD","params":{"SLOT":0}}`. Confirm the installed signature before use. Parameter names and values receive syntax checks. Firmware interprets their meaning. The server refreshes discovery before sending a single script. The existing `gcode` route still accepts arbitrary scripts. Inspect the current state before any decision about an uncertain outcome. Acknowledgement alone cannot establish motion, feed, cutter return, successful tag programming or safe drying.

On RC5 use filtered discovery, `query_objects` for the named objects, `logs` with a matching pattern and `gcode` for authorized scripts. The new summaries and shortcuts require a separately approved update.
