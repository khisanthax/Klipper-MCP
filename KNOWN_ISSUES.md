# Known issues and evidence gaps

Track milestones and closure criteria in [GitHub Issues](https://github.com/khisanthax/Klipper-MCP/issues). Update this document when evidence changes.

| Issue | What is unresolved | Workaround or next check |
| --- | --- | --- |
| [#2 Firmware compatibility · closed](https://github.com/khisanthax/Klipper-MCP/issues/2) | Separate object reads and per-source coverage now handle registry omissions in simulation. Help also omits unnamed handlers. Macro parameters, defaults and indirect calls can be incomplete. | Compare live config and help. Refresh after upgrades. Use raw command support for target-specific commands. |
| [#3 Physical acceptance](https://github.com/khisanthax/Klipper-MCP/issues/3) | Motion, heaters, filament operations, emergency stop, printer-side file updates, restore, firmware updates, power and service changes have no live write qualification. | Keep simulation and physical evidence separate. The issue does not authorize hardware actions. |
| [#4 Optional cameras and services · synthetic check closed](https://github.com/khisanthax/Klipper-MCP/issues/4) | An original proxy feed returned HTTP 502 and another upstream source was intermittent. Journal visibility depends on existing permissions. | A separately configured snapshot source worked. Check the named source and access policy. The underlying outage remains unverified. Named source, registry outage, empty image and recovery checks passed in simulation. |
| [#5 Benchmark and accuracy · fixture closed](https://github.com/khisanthax/Klipper-MCP/issues/5) | The prior field sample was small. No labeled field failures establish causal accuracy. Untimed log entries, clock offsets and retention limit correlation. | The [48-message review](REVIEW_REPORT.md#19--diagnostic-evidence) retained four misses and one false positive. Check raw logs, event time and source before drawing conclusions. |
| [#6 Release readiness](https://github.com/khisanthax/Klipper-MCP/issues/6) | The [release candidate checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/49035841470) passed on Windows, Ubuntu and macOS. Ubuntu skipped the Windows OpenSSH and four display tests. macOS skipped the Windows check. Desktop chat, hardware evidence and multi-day stability remain open. | Review Actions results and the clean checkout procedure. A single passing CI build cannot certify hardware. |
| [#7 Bambu Lab and AMS](https://github.com/khisanthax/Klipper-MCP/issues/7) and [#8 Elegoo](https://github.com/khisanthax/Klipper-MCP/issues/8) | No adapters are implemented. | These are future research topics outside the Klipper release gate. |

## RC4 and RC5

After switching versions, fully close older clients before writes. [Fresh RC5 sessions](REVIEW_REPORT.md#32--independent-launch-and-recovery-review) passed. [Historical summaries](https://github.com/khisanthax/Klipper-MCP/issues/14) still examine one bounded page. Check older pages in history. [Timing samples](REVIEW_REPORT.md#31--fleet-regression-and-performance) showed a higher median first response with overlapping ranges.

RC4 can omit a long job from a short incident query because it forwards the start filter. Use the [RC4 workaround](docs/OPERATIONS.md#short-incident-windows). Compact text can also hide a late trigger. Check `logs` for context. Malformed optional metadata can block an overview. Try a targeted command or object lookup. RC5 includes the corrections. Use the [documented rollback sequence](docs/MIGRATION.md#rc4-to-rc5) to avoid mixing version metadata. The [RC5 check](REVIEW_REPORT.md#28--regression-and-rc4-migration-readiness) confirmed the shutdown IDs on real job history. The [operational review](docs/OPERATIONAL_QUALIFICATION.md#incident-reconstruction) recovered four recorded outcomes in source. One undated interruption lacked a usable end time. Eight camera images decoded once. Continued availability and image freshness remain unverified.

## Client qualification

VS Code's editor API made a native call. Copilot chat remains open. Cursor discovered 18 tool schemas. Its signed-out host made no call. After removal the tested status file was absent. Claude Desktop and Windsurf were unavailable. Test these paths with isolated, approved accounts and fixture data. No personal settings or model sessions were used.

[#10](https://github.com/khisanthax/Klipper-MCP/issues/10) tracks incomplete native client tests, platform-specific paths and optional ChatGPT assessment. See the [matrix](CAPABILITY_MATRIX.md#ai-client-compatibility). An executable or settings file can survive an uninstall. Clients may require trust, sign-in, organization approval or separate tool permissions. User settings backups may contain private data. Protect the backup directory. Close clients during setup. If different clients point at different profiles, explicitly select a common file and update the intended clients. Each running client has its own cache. File edits use shared locks.

**Resolved during qualification.** Removal of the last Codex server initially kept the original file when its implicit parent disappeared. The current check distinguishes implicit, explicit and inline tables. The old registration can be removed with the updated manager.

## Operational boundaries

- Discovery caches can survive external edits until expiry. Request refresh after maintenance. The loaded macro and the file on disk can differ.
- Whole-tree restores are sequential. Use expected_sha256 to catch stale edits. A different account, host, URL alias, arbitrary macro or external editor can bypass coordination. A checksum verifies bytes. It cannot verify firmware acceptance.
- Files and camera frames are buffered. Large data transfers and unrestricted subscriptions can consume memory. Observation windows end when the request ends. The mixed recovery test uses bounded synthetic sessions. It cannot certify continuous service over days.
- HTTP or WebSocket loss can leave an operation in an unknown state. Inspect live state before retrying.
- Generic raw APIs and SSH can return sensitive data. Text masking is partial. Keep results in ignored storage.
- No project software license has been approved. See [provenance](THIRD_PARTY.md).

The [published x64 installer](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.6) is unsigned. Shell integration, signed-in desktop AI chat and cloud model behavior still need acceptance. The CLI is tested from a wheel. There is no approved PyPI publication or project license.

A previously skipped second Tk test on Windows was resolved with one shared Tk interpreter. On Linux without a display, GUI tests still skip. The [setup guide](docs/QUICKSTART.md) documents unsigned distribution and optional SSH requirements.

The [migration guide](docs/MIGRATION.md) covers known literal history defaults. Customized predecessor code or unresolved history routes may need review. The rehearsal leaves the active installation in place. After an authorized switch, previously opened clients can retain old server processes. Fully quit them and reopen before writing. [Field audit](REVIEW_REPORT.md#23--rc4-post-installation-field-audit). The CLI has passed isolated wheel tests on Windows, macOS and Ubuntu.

## RC6 field coverage

[RC6](REVIEW_REPORT.md#40--rc6-deployment) reproduced an existing network timeout on one profile. Its actual controller state remains unknown until the endpoint can be reached. Scope a fresh fleet_status to that target once online. Fully exit old hosts before writes. Use the [RC5 rollback procedure](docs/MIGRATION.md#rc5-to-rc6) if required.

## Native MMS coverage

[RC5 #15](https://github.com/khisanthax/Klipper-MCP/issues/15) lacks a native MMS summary. Use object queries and filtered discovery on that version. [Source support](docs/OPERATIONS.md#btt-mms-and-vivid) depends on the fields and commands the controller exposes. Missing fields, inactive values and observed sensor transitions require distinct interpretation. Command group names describe function and give no safety classification.
