# Roadmap

The approved objective is comprehensive local Klipper and Moonraker access through a maintainable MCP server. Preserve the complete read and write paths while improving evidence and compatibility. The project remains independent of other assistant applications.

| Phase | State | Exit evidence |
| --- | --- | --- |
| Discovery and implementation | Completed | Multi-profile transport, command discovery, configuration management, administration, simulation and Codex registration |
| Critical review | Completed | Controller-aware evidence, command-path corrections, configuration verification, comparisons and trends |
| Qualification and recovery | Completed for read operations and simulation | Repeated installation tests, live reads, partial recovery and backup verification. Hardware acceptance remains separate. |
| [Public review preview](https://github.com/khisanthax/Klipper-MCP/milestone/1) | [Released v1.0.0-rc.1](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.1) | [#1](https://github.com/khisanthax/Klipper-MCP/issues/1) closed after privacy review, reproducible demonstration, CI, public links and versioned release. |
| [Shared installer](https://github.com/khisanthax/Klipper-MCP/issues/9) | Clean setup and native removal audit complete for the documented subset | One runtime, a shared profile path, selectable clients, reversible settings and separate evidence for native discovery and invocation. |
| [Compatibility and qualification](https://github.com/khisanthax/Klipper-MCP/milestone/2) | In progress | Extend [native client checks](https://github.com/khisanthax/Klipper-MCP/issues/10) and assess optional ChatGPT access separately. Resolve or explicitly document firmware, camera, test and platform gaps before stable release. |
| [Future adapter investigations](https://github.com/khisanthax/Klipper-MCP/milestone/3) | Research backlog | Bambu Lab and resin compatibility notes only. No adapter implementation authorized. |

## Compatibility delivery

[Release candidate 6](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.6) is available with an offline Windows x64 installer, Python wheel, source package and checksums. [Start here](docs/QUICKSTART.md) or [review migration](docs/MIGRATION.md).

| Completed issue | Qualification |
| --- | --- |
| [#2 Firmware variants](https://github.com/khisanthax/Klipper-MCP/issues/2) | Absent, partial and split-query results, runtime-only macros, source labels and unrestricted dispatch. |
| [#4 Camera availability](https://github.com/khisanthax/Klipper-MCP/issues/4) | Simulated registry outage, named feed failure, alternate access, timeouts and recovery. |
| [#5 Benchmark](https://github.com/khisanthax/Klipper-MCP/issues/5) | [Source](REVIEW_REPORT.md#20--repeated-failures-and-recovery) ran 50,000 calls. [RC4 on Windows](REVIEW_REPORT.md#22--rc4-qualification) ran 15,000 calls. Five simulated outage types and 168 additional synthetic diagnostic cases. |
| [#11 Windows setup](https://github.com/khisanthax/Klipper-MCP/issues/11) | Downloaded setup, windowed editor, profile retention, registration, status and uninstall. |
| [#12 Packaging and coordination](https://github.com/khisanthax/Klipper-MCP/issues/12) | Three-platform wheel and uvx checks, competing MCP processes and stale-write protection. |
| [#13 Migration](https://github.com/khisanthax/Klipper-MCP/issues/13) | Rollback rehearsed. [Post-installation audit](REVIEW_REPORT.md#23--rc4-post-installation-field-audit) verified RC4 in two fresh Codex sessions and compared live read results with the prior runtime. Original installation retained for recovery. |

## Reliability review

[Diagnostic evaluation](REVIEW_REPORT.md#19--diagnostic-evidence) now separates 80 development cases, 40 challenge cases and 48 later review messages. [Sustained checks](TEST_PLAN.md#diagnostic-and-recovery-regression) cover broken connections, unusable status, malformed acknowledgements and in-flight edits. Installation tests cover wrong profile files, variable errors and unreachable services. Keep field diagnostic validation, longer unattended observation and remaining desktop sessions open. The current scope adds no printer families or new MCP tools.

## Operational adoption

Five real controllers and 18 tool interfaces were rechecked in [passes 24 and 25](REVIEW_REPORT.md#24--operational-adoption). The source now handles short incident windows and shares discovery reads. See the [independent qualification](docs/OPERATIONAL_QUALIFICATION.md) for call counts and outstanding decisions. RC5 packages these corrections. [Packaged regression checks](REVIEW_REPORT.md#28--regression-and-rc4-migration-readiness) passed on real reads and isolated simulated changes. [Deployment and recovery](REVIEW_REPORT.md#32--independent-launch-and-recovery-review) passed. Keep the [migration guide](docs/MIGRATION.md#rc4-to-rc5) for older installations.

## Maintenance priorities

RC6 is the approved operational baseline. Keep verified RC5 recovery material. Public distribution remains a preview. These priorities guide triage during ordinary use. They do not initiate development.

| Priority | Evidence or decision needed | Tracker |
| --- | --- | --- |
| 0 · Immediate | If a confirmed problem risks data, unsafe replay or loss of access, stop affected writes, preserve evidence and verify recovery. No current migration blocker. | [Reporting workflow](AGENTS.md#operational-findings) |
| 1 · Operational accuracy | Check older incident coverage, independently label diagnostic misses and false alarms, and record observed connection, camera or latency failures during normal use. Track reproducible unnecessary calls with before and after counts. | [History #14](https://github.com/khisanthax/Klipper-MCP/issues/14) · [Reliability #6](https://github.com/khisanthax/Klipper-MCP/issues/6) |
| 2 · Compatibility and packaging | Complete native desktop checks when environments are available. Keep optional ChatGPT assessment separate. Check ordinary-user setup, obsolete metadata and automated installer coverage before a future release. | [Clients #10](https://github.com/khisanthax/Klipper-MCP/issues/10) · [Packaging #6](https://github.com/khisanthax/Klipper-MCP/issues/6) |
| Gated | Require separate approval for physical tests, licensing, signing, stable release and package-index publication. Other printer families remain deferred research only. | [Hardware #3](https://github.com/khisanthax/Klipper-MCP/issues/3) · [Release #6](https://github.com/khisanthax/Klipper-MCP/issues/6) · [Research #7](https://github.com/khisanthax/Klipper-MCP/issues/7) and [#8](https://github.com/khisanthax/Klipper-MCP/issues/8) |

## After RC5 deployment

[Operational review](REVIEW_REPORT.md#32--independent-launch-and-recovery-review) completed for one deployment. Track these follow-ups separately.

- Test historical pagination across page boundaries with long jobs, duplicate records and missing end times.
- Clean up superseded installer metadata on future version changes while preserving external profiles and rollback.
- Automate published installer qualification on disposable Windows systems, including clean setup, upgrade, rollback, shortcut targets, uninstall registration and native client invocation.

## Outstanding desktop qualification

Prioritize [#10](https://github.com/khisanthax/Klipper-MCP/issues/10). Verify native tool discovery, a status result and removal in individual desktop applications using isolated settings and fixture printers. Record application version, OS and permission barriers. CLI evidence is complete for the documented versions. The [desktop check](TEST_PLAN.md#desktop-and-service-qualification) verified VS Code discovery, invocation and removal through the editor API. Cursor discovered 18 schemas. Verify signed-in Cursor and Copilot chat and obtain test environments for Claude Desktop and Windsurf. Physical acceptance, real camera reliability, field diagnostic accuracy and stable readiness remain [open](KNOWN_ISSUES.md). The [license decision](docs/LICENSING.md) stays with the owner. No public package-index upload is scheduled.

## BTT MMS maintenance

[Issue #15](https://github.com/khisanthax/Klipper-MCP/issues/15) covers native ViViD discovery, status, diagnostics and advertised commands. [Qualification](REVIEW_REPORT.md#36--mms-qualification) covers source and simulation. [RC6 field reads](REVIEW_REPORT.md#40--rc6-deployment) passed on a native controller. Complete the outstanding connection check when the existing endpoint is available. Compare future incident evidence during ordinary work. Physical actions stay under [#3](https://github.com/khisanthax/Klipper-MCP/issues/3).
