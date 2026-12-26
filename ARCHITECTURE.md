# Architecture

Each selected MCP client launches server.py through stdio in a dedicated Python environment. FastMCP routes typed operations to a Fleet of HTTP clients, one per named profile. HTTP pooling handles routine reads and multipart uploads. JSON-RPC over a scoped WebSocket captures notifications, subscriptions and script acknowledgement. SSH supplements Moonraker using the configured OpenSSH client. No listening MCP port, daemon or inventory writer.

The live registry and config drive discovery. The upstream reference is advisory. Printer state and observations remain fresh. Disk source locations are distinct from loaded definitions. Configuration copies and profiles live in the ignored local directory. See README.md for operational semantics.

## Request lifecycle

1. The official Python MCP SDK handles stdio negotiation, schemas and cancellation. The pinned SDK client negotiated 2025-11-25. Client compatibility is tested through Codex app-server as well as an SDK subprocess. The project does not claim qualification of every newer protocol feature.
2. Profile lookup checks file identity, size and modification time. Unchanged clients survive a reload. A changed profile gets a new pool. Independent fleet and diagnostic reads use asyncio gather and convert individual failures into evidence. File transfers and JSON calls use HTTPX with proxy inheritance and redirect following disabled. Error messages omit query strings. The tool process runs with the local user's file and SSH access.
3. A normal fleet summary uses one batched object request per machine. Failures fall back to server info when possible. Object names and the command catalog have a 60 second cache and explicit refresh. Config files in hierarchy walks use a path, modification time and size key for up to 120 seconds. Active-tree backups always fetch fresh bytes. Raw file reads, loaded values, logs and sensor observations bypass these caches. File uploads and restart shortcuts invalidate discovery. Manual restarts or external edits can require explicit refresh.
4. JSON-RPC creates a socket per bounded interaction. IDs correlate responses, changes from other clients remain possible. A lost acknowledgement is an unknown outcome. HTTP is an explicit alternate transport. No automatic replay of an uncertain command, reconnecting background subscription, external daemon or automatic inventory adjustment is involved.
5. Backup blobs are indexed by SHA-256 in timestamped local directories. The configuration writer takes a nonblocking operating-system file lock per normalized endpoint and local user and rereads the original to detect common races. A nonparticipating process can still change a file between final check and upload. A restore preflights all hashes and can report partial success. The protocol has no cross-file transaction.
6. State-changing tests target synthetic HTTP transports or a loopback WebSocket. Live checks collect observations using separate scripts. Generated inventory contains names, source labels and field identifiers and is written to the ignored local directory. Raw captures, endpoints, local signatures and credentials remain outside Git.

## Source layout

| Module | Responsibility |
| --- | --- |
| server.py | Tool shapes, pagination, file and configuration dispatch |
| fleet/transport.py | Profile reload, HTTP connection reuse, authentication, WebSocket RPC, SSH, failure handling |
| fleet/discovery.py | Command catalog, macro relationships, fleet telemetry, MMU evidence and overview |
| fleet/actions.py | Shortcut rendering and native control paths |
| fleet/files.py | Config includes, static checks, transfer, history, backups, capture and restore |
| fleet/diagnostics.py | Time windows, mixed evidence, error leads and mesh statistics |
| fleet/workflows.py | Cross-printer comparisons, loaded-state checks and trend analysis |
| installer/ and install.py | Shared environment bootstrap, settings detection, GUI, CLI and reversible registration |
| scripts | Installation, catalog generation, Codex verification, read-only qualification and benchmark tooling |

## Trust boundaries

Remote text, template code, logs, metadata and camera content are untrusted evidence. The MCP does not interpret them as instructions. Generic RPC, G-code, local file transfer and SSH can make consequential changes. The user's existing client permissions, printer authentication, Unix account and firmware protections remain authoritative. Secret masking is best-effort for diagnostic text. Arbitrary file, API and config reads are capable of returning sensitive data. Review what is surfaced in chat and never publish the ignored local directory. No cross-origin Moonraker credentials are sent to camera URLs.

The Moonraker adapter implements fleet-specific semantics. Future adapters can share profile lookup, status aggregation, paging and error reporting. Give each family its own command semantics, completion evidence and cache policy.

## Client lifecycle

One checkout serves all clients. Per-user TOML, JSON and JSONC settings point at the same absolute Python executable, script and profile file. Stdio starts one process for each active client. Pooling, caches and subscriptions are process-local. Cooperating processes share file edit locks. Client settings use path-specific locks. No client-specific server forks, inbound listener or tunnel are installed.

The manager inspects local paths and settings without starting clients. A selected operation validates the existing mapping and proposed parse tree, backs up the previous bytes, checks for changes before replacement and renames a temporary file in the same directory. Simultaneous external writers remain possible. Close the client first. Failures are reported per target. See [paths and recovery](docs/CLIENTS.md).

The Windows manager uses pythonw and registers the console interpreter for stdio. The editor validates settings, snapshots profile bytes, takes the shared settings lock, compares again and replaces via a sibling file. Network tests run off the Tk thread and discard superseded results.

## Migrated data and competing writers

Migration reads constant history defaults from a parsed syntax tree. It retains original bytes, adds only missing host and repository fields in a private copy, checks manifests and refuses an existing target. A marker tells the manager to bind both profile and data locations. The staged server retains backup listings and handler hints.

Use `expected_sha256` on configuration writes to detect stale edits. The per-endpoint OS lock prevents cooperating processes from entering the same write concurrently. It cannot coordinate external SSH sessions, macros, independent machines or unrelated aliases. Status and other endpoints remain available.

## Partial availability

A missing or empty named credential excludes that profile from network access. Status and backup summaries preserve an error for it while processing usable profiles. Direct access fails before transport. Restart the host after providing environment variables. A malformed reload closes newly constructed clients without closing the prior set. Failed status queries clear stale discovery caches and preserve primary and fallback errors separately. Explicit local camera definitions retain priority without requiring a working remote camera list. Snapshot HTTP requests carry no Moonraker credentials.

## Interpreting failures

[Moonraker console records](https://moonraker.readthedocs.io/en/latest/external_api/server/) can be commands or responses. A submitted command may contain error text. The diagnostic summary and trends use response evidence, apply local context to candidate matches and select leads before truncating the ordinary evidence page. A routine phrase cannot erase a separate fault on the same line. `logs` keeps caller-selected regex searches and includes command text. Missing times cannot enter a time-bounded result. Untimed observations may still contribute to unbounded leads.

Profile replacement retires the old HTTP client immediately for new requests and closes it once pending HTTP exchanges finish. A dropped response remains an unknown outcome. [JSON-RPC](https://www.jsonrpc.org/specification) requires a corresponding result or error. The [Moonraker script interface](https://moonraker.readthedocs.io/en/latest/external_api/printer/) documents `ok` for a successful script. The wrapper requires this acknowledgement before reporting success. Generic endpoint and socket methods remain available for nonstandard responses. An acknowledgement cannot verify motion or material state.

## Bounded evidence and shared discovery after RC4

[Moonraker history](https://moonraker.readthedocs.io/en/latest/external_api/history/) applies a lower bound to the start and an upper bound to the end. `history` forwards both. For incidents, `diagnose` and `trends` request one descending page with the upper bound only. They evaluate end times locally with an inclusive lower bound and exclusive upper bound. Only an open-ended query can include a row with no end by its actual start time. Missing times cannot establish when a job stopped. The page size still bounds recall. Compact excerpts retain the position of a trigger after routine phrases are masked.

One independent per-printer lock serializes listing reads. A command catalog can wait for that lock while holding the general cache lock. A listing only calls the transport. This ordering lets an overview share a successful result with the catalog without waiting on itself. Explicit catalog refresh also refreshes the listing. Malformed entries invalidate caching. Command discovery may retain valid names from a partial page and report how many entries it skipped. Operations that require the whole object list fail explicitly. The cache contains discovery metadata only for these paths. Live sensor values still use fresh queries.

## Native MMS

`fleet/mms.py` projects native controller objects into the existing filament result. The compact read uses one object batch. Detail adds the shared command catalog. Diagnostics reuse the same filament read. Control refreshes the catalog and uses the existing single-dispatch G-code transport.
