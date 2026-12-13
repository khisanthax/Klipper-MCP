# RC4 operational qualification

Historical evidence from the earlier runtime follows. For current RC5 results see [fleet regression](../REVIEW_REPORT.md#31--fleet-regression-and-performance), [instruction verification](../REVIEW_REPORT.md#33--operational-baseline) and [maintenance priorities](../ROADMAP.md#maintenance-priorities).

2026-12-12 · [Installed preview](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.4) · [Source corrections](https://github.com/khisanthax/Klipper-MCP/commit/5fa1e60fbc77c330f7bf8fe20c70e70eabfe8ef6) · [Pass findings](../REVIEW_REPORT.md#24--operational-adoption)

## What passed

Two fresh Codex app-server processes read the saved registration. Both launched the installed RC4 interpreter and script, exposed 18 tools, reached all five real controllers and returned the ten expected backup IDs. An older running host retained previous server processes. Fully exit earlier hosts before any separately approved writes. A newly opened chat in an existing host can reuse earlier state.

A separate stdio client used the registered runtime, profile file and data directory for the field exercise. The installed run returned 109 successful calls across 15 tools. Current source repeated the 101 non-image calls with those same profiles. The counts below cover the installed workflow suite only. Benchmarks, fresh Codex probes, the separate incident comparison and simulation are excluded. Some reads happened during active jobs. No physical operation, remote file edit, assignment, service change or restore was requested.

| Interface | Installed calls | Evidence and limits |
| --- | ---: | --- |
| `fleet_status` | 5 | Per-printer detail with bed and hotend telemetry. No query or fallback errors. Separate native sessions checked the combined fleet. |
| `discover` | 5 | Refreshed overviews, 1,326 command entries and 492 macro entries summed across profiles. No component failure reported. Names can recur across profiles. |
| `inspect_command` | 5 | Loaded definition and on-disk location for a known macro on each profile. No macro execution. |
| `query_objects` | 5 | Bounded WebSocket subscriptions returned ready state. A subscription need not see a change. |
| `moonraker` | 5 | Read-only server information by RPC agreed with printer readiness. |
| `filament` | 5 | AFC and Happy Hare each reported four lanes or gates. Four available native spool connections reported connected. No physical feed check. |
| `history` | 5 | Twenty recent records per controller, including active jobs, cancellations, interruptions and shutdowns. |
| `diagnose` | 11 | Five service reports, two tool-change reports and four bounded investigations. See the accuracy limits below. |
| `trends` | 5 | Ten-job samples, grouped outcomes and matching log evidence. No source error reported. |
| `logs` | 16 | Console, Klipper and Moonraker on all five, plus one configured recorder. Only one of the five three-line Klipper samples had parseable times. |
| `bed_mesh` | 6 | Four active matrices and one saved matrix on a controller with no active samples. No probing. |
| `configuration` | 19 | Five include checks, five pairwise loaded-section comparisons, five backup listings and four configured archive histories. No missing includes. Compared one section per side each time. |
| `file_manager` | 5 | Nonempty configuration reads with a two-line display limit. |
| `host_command` | 4 | Four configured SSH routes returned successful, nonempty identity reads. No route expected on the other profile. |
| `snapshot` | 8 | Eight named views decoded in memory with matching MIME types. No image retained. Freshness and continuous availability remain unknown. |
| `gcode` | 1 simulated | Exactly one synthetic HTTP script request and acknowledgement. |
| `control` | 1 simulated | Exactly one simulated pause with physical outcome explicitly unverified. |
| `backup_config` | 1 simulated | Temporary full capture from a loopback config root. Index, SHA-256 and stored bytes matched. |

The last three rows used installed RC4 with a disposable profile. The [automated check](../scripts/operation_check.py) also passed against current source. Simulation does not verify every parameter combination or authorize live actions. The original settings and data remain available for [rollback](MIGRATION.md#switch-and-rollback). All 185 original data files, 158 indexed blob references and five profile definitions passed the migration comparison with the intended archive defaults. Twenty-two installed program and reference files matched the release. The [previous paired audit](../REVIEW_REPORT.md#23--rc4-post-installation-field-audit) compared the two implementations directly. This pass reused that evidence without starting another copy of the retired server.

## Incident reconstruction

From each printer's recent history, select a shutdown or interruption when present, otherwise a cancellation. Four selected jobs had a known end. Use the interval starting 180 seconds before that end and stopping 61 seconds after it. Match the exact job ID and outcome in `diagnose`, then check the outcome count in `trends`.

| Evidence | RC4 short window | RC4 widened to include job start | Corrected source, short window |
| --- | ---: | ---: | ---: |
| Shutdown jobs found | 0/3 | 3/3 | 3/3 |
| Cancellations found, kept separate | 1/1 | 1/1 | 1/1 |
| Jobs lacking an end time | 1 excluded | 1 excluded | 1 excluded |

A successful response originally concealed missing evidence. Native history filters the lower bound by start time. [RC4 operators should include the job start](OPERATIONS.md#short-incident-windows). Source now filters a bounded page by outcome time. No extra history request is required. A full page can still miss older records. The four short windows produced no timestamped fault leads. Limited log retention and untimed records prevent a causal conclusion. The interruption had no observed end to use as a time anchor.

One compact diagnostic preview hid the trigger beyond the displayed prefix. After correction, all 18 sampled timed tool-change previews across two controllers showed a candidate term. This checks readability only. [Synthetic evaluation](../REVIEW_REPORT.md#19--diagnostic-evidence) still gives 20 true positives, 23 true negatives, four misses and one false alarm on the 48-message review. Earlier development and challenge sets give 80/80 and 39/40 correct respectively. None is an independently labeled sample of field failures.

## Cost and consistency

Each row is **one logical MCP call**. Timings are median milliseconds from client dispatch through response. HTTP counts cover the printer transport, excluding SSH, WebSocket and the private counter probe. One tool-change target also used its recorder over SSH. Token estimates use compact structured JSON with `o200k_base`. They exclude MCP envelopes, schema descriptions, images and model prompts. Both runs used the installed Windows interpreter. The source run imported the reviewed checkout in a separate process. The first diagnostic includes first use of the fleet after initialization.

| Read | Calls per version | RC4 ms | Source ms | HTTP RC4 → source | Tokens RC4 → source |
| --- | ---: | ---: | ---: | ---: | ---: |
| All five, compact status | 10 | 244.99 | 246.09 | 5 → 5 | 512 → 496 |
| First tool-change report | 2 | 755.89 | 616.76 | 14 → 13 | 4,566 → 4,612.5 |
| Warm tool-change report | 6 | 275.38 | 284.51 | 10 → 10 | 4,566 → 4,612.5 |
| Refreshed overview | 2 | 249.00 | 184.53 | 11 → 10 | 738.5 → 738.5 |
| Filament state after overview | 2 | 224.50 | 222.72 | 4 → 4 | 798.5 → 798.5 |

- Compact status inclusive p95 was 250.75 ms on RC4 and 247.52 ms on source. Warm diagnostic p95 was 320.40 and 308.75 ms. Samples are small and live payloads change.
- Initial development-interpreter first diagnoses took a median 2,053 ms. Repeating the cache comparison on the same installed interpreter in balanced order gave 682 ms on RC4 versus 684 ms with the cache correction, four first calls per side. The reliable improvement is one fewer object-list request on each of the two cold paths. These samples do not establish a latency or token reduction from the code change.
- For a lane or spool question, a warm `filament` read used about 83% fewer estimated tokens than a warm tool-change diagnosis in this sample. It omits historical troubleshooting evidence. Use the larger report when investigating a failure. Avoid repeating status, discovery or SSH when the requested tool already provides the evidence.
- [Prior paired comparison](../REVIEW_REPORT.md#23--rc4-post-installation-field-audit) measured predecessor versus RC4 cold time through first status at 2,669 versus 1,722 ms. Warm medians were 257 versus 255 ms and inclusive p95 was 509 versus 275 ms. An earlier MCP benchmark reported 392 ms and 507 tokens for fleet status, 307 ms and 3,813 tokens for a tool-change report. Different sessions, targets and evidence volumes limit comparisons.

## Recovery and remaining gates

Both the installed runtime and corrected source completed 1,000 loopback calls with ten each of gateway failures, dropped connections, broken JSON, empty status and missing status. Each recovered on all 50 subsequent requests, with 32 HTTP connections, 2,000 primary queries and 50 fallback reads. No submitted action was replayed. The tests ran for seconds. Multi-day behavior and real network outages remain unqualified.

1. Use the RC4 workaround only on RC4. On RC5 check history pages for older incidents. Qualify the next versioned build and obtain approval before changing an installed runtime. Preserve a recovery copy and close earlier client hosts.
2. [Desktop clients](https://github.com/khisanthax/Klipper-MCP/issues/10) need approved test accounts for Cursor and Copilot Chat plus suitable Claude Desktop and Windsurf environments. Require actual tool invocation, returned fixture data and removal checks. Optional ChatGPT connectivity is separate.
3. Obtain independent, privacy-reviewed diagnostic labels and sustained field observation. Track camera intermittency separately. The existing application-level mapping and service discrepancies remain outside MCP changes.
4. Obtain separate [physical test approval](https://github.com/khisanthax/Klipper-MCP/issues/3) before any live write. [Release readiness](https://github.com/khisanthax/Klipper-MCP/issues/6) also needs ordinary-user Windows acceptance, an owner [license decision](LICENSING.md) and a signing decision. No stable release or public package-index upload follows from this review.
