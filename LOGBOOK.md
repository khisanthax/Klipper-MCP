# Development logbook

Newest entries come first. Times are Eastern with UTC offsets. Historical entries preserve the original results using sanitized descriptions and recorded commit times. The earlier identifiers describe the predecessor work only. The public source starts with a separate initial commit. For an entry in its own commit, use [file history](https://github.com/khisanthax/Klipper-MCP/commits/main/LOGBOOK.md) to find the recording revision.

## 2026-12-26T19:18-05:00 · Pass 40 · RC6 deployment and rollback

Published [996ca0a](https://github.com/khisanthax/Klipper-MCP/commit/996ca0a77b798ae96fa0d92479a29f1aca68035c) and checked all four anonymous downloads. [Review](REVIEW_REPORT.md#40--rc6-deployment) records the initial comparison, registration and probe errors and successful corrections. Native read calls verified [MMS #15](https://github.com/khisanthax/Klipper-MCP/issues/15) after setup. Public workflows passed on all three systems. Updated CAPABILITY_MATRIX.md, KNOWN_ISSUES.md, ROADMAP.md, README.md and download guides. Prior data and rollback material verified. One prior endpoint timeout still limits acceptance. Next confirm connectivity once available. [Release work #6](https://github.com/khisanthax/Klipper-MCP/issues/6) and [supervised hardware #3](https://github.com/khisanthax/Klipper-MCP/issues/3) remain separate.

## 2026-12-26T19:12-05:00 · Pass 39 · RC6 read checks

From 4f67a7c, checked slot and accessory evidence and reconciled command groups after correcting a probe argument. [Review](REVIEW_REPORT.md#39--rc6-read-only-staging) records the pre-existing connectivity gap. README.md and docs/OPERATIONS.md distinguish versions. Next verify published packages and fresh-session routing under [#6](https://github.com/khisanthax/Klipper-MCP/issues/6).

## 2026-12-26T19:12-05:00 · Pass 38 · Windows checks

From 4f67a7c, verified clean, repeat, upgrade and rollback with isolated clients. Fixed the test environment after a missing uvx executable. Windows passed 226 tests, demo, soak and package checks. Updated TEST_PLAN.md and docs/MIGRATION.md. Next check [native MMS](https://github.com/khisanthax/Klipper-MCP/issues/15) with authorized observations.

## 2026-12-26T19:12-05:00 · Pass 37 · Package RC6

After 4f67a7c, updated pyproject.toml, CHANGELOG.md, installer/windows.iss and scripts/upgrade_check.py for [MMS #15](https://github.com/khisanthax/Klipper-MCP/issues/15). Corrected the test-plan edit. Built the offline package and both Python archives. Next check rollback under [#6](https://github.com/khisanthax/Klipper-MCP/issues/6).

## 2026-12-26T18:51-05:00 · Pass 36 · MMS qualification

After 50e57e0, checked 114 advertised names and replayed object field layouts with synthetic values. Loopback invocation passed. Windows passed 226 tests, the demo and 100 mixed calls. Updated README.md, CAPABILITY_MATRIX.md, TEST_PLAN.md and [review](REVIEW_REPORT.md#36--mms-qualification). Next compare [#15](https://github.com/khisanthax/Klipper-MCP/issues/15) during authorized field use. RC5 stays active.

## 2026-12-26T18:51-05:00 · Pass 35 · MMS review

Reviewed fleet/actions.py and fleet/diagnostics.py for [#15](https://github.com/khisanthax/Klipper-MCP/issues/15). Added advertised actions, incident filtering and tests/test_mms.py coverage for uncertain outcomes. Corrected a stale group expectation after one failure. Seven targeted cases passed. See docs/OPERATIONS.md. Next verify through the MCP protocol.

## 2026-12-26T18:51-05:00 · Pass 34 · Native MMS gap

From 50e57e0, [#15](https://github.com/khisanthax/Klipper-MCP/issues/15) records a priority 1 RC5 gap. With mms and mms slot 0, filament should show slot evidence but reported an unknown controller. Operators needed separate object and command queries. Use query_objects and discover on RC5. Added fleet/mms.py, fleet/discovery.py and server.py integration. Four fixture tests passed. ARCHITECTURE.md, KNOWN_ISSUES.md and ROADMAP.md track scope. Next verify command grouping and missing evidence.

## 2026-12-12T20:55-05:00 · Pass 33 · RC5 operational baseline

Following 8657dee, verified persistent MCP-first instructions in a fresh read-only Codex session. Registration still selects RC5. Runtime and profile fingerprints matched. No printer action or software change. AGENTS.md and ROADMAP.md define reporting and priorities. Updated KNOWN_ISSUES.md, CAPABILITY_MATRIX.md, docs/OPERATIONAL_QUALIFICATION.md and [review evidence](REVIEW_REPORT.md#33--operational-baseline). All 197 internal links resolved. Privacy, dependency, lint and format checks passed. The sandbox delayed fixture testing. The normal Windows run passed the 18-tool demo and 219 tests. Track [history coverage #14](https://github.com/khisanthax/Klipper-MCP/issues/14) and [release gates #6](https://github.com/khisanthax/Klipper-MCP/issues/6). Next record confirmed findings during ordinary work. No speculative implementation.

## 2026-12-12T18:16-05:00 · Pass 32 · Native acceptance

Two new Codex processes launched RC5 and invoked tools after a probe variable collision was corrected. Verified package, data and recovery integrity. No migration defect found. REVIEW_REPORT.md, KNOWN_ISSUES.md and ROADMAP.md record session lifetime, pagination and future Windows setup work. Close older hosts before writes. Continue [desktop qualification](https://github.com/khisanthax/Klipper-MCP/issues/10) separately. [Migration record](https://github.com/khisanthax/Klipper-MCP/issues/13).

## 2026-12-12T18:16-05:00 · Pass 31 · Installed regression

Verified all five controllers, 15 live interfaces, three simulated operations and all three previously missed shutdowns. All 219 Windows tests passed. REVIEW_REPORT.md and CAPABILITY_MATRIX.md distinguish observed coverage from simulation. First response median rose by 183 ms in a small sample. Next check fresh native processes and recovery independently.

## 2026-12-12T18:16-05:00 · Pass 30 · Authorized switch

From 05564ff, deployed the verified e0872d8 release to a separate program directory to preserve the open RC4 runtime. Saved and checked recovery files and rehearsed registration reversal. Updated operator guidance. See REVIEW_REPORT.md and docs/MIGRATION.md. Next verify real reads through the saved command.

## 2026-12-12T17:48-05:00 · Pass 29 · Published RC5 verification

- Verified [RC5](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.5) at [e0872d8](https://github.com/khisanthax/Klipper-MCP/commit/e0872d8dc0a22f09335fb7350824e43e6dd2b0c3). Corrected a missing download directory in the test harness. Anonymous retrieval matched all four assets, three checksums and all 92 tagged paths. Downloaded uvx, setup, upgrade and rollback checks passed. See the [public review](REVIEW_REPORT.md#29--independent-release-qualification).
- Updated README, matrix, roadmap, known issues and review. Keep the installed RC4 version pending authorization. [Migration procedure](docs/MIGRATION.md#rc4-to-rc5) and [desktop checks](https://github.com/khisanthax/Klipper-MCP/issues/10) remain separate from physical approval and [stable release decisions](https://github.com/khisanthax/Klipper-MCP/issues/6).

## 2026-12-12T17:47-05:00 · Pass 28 · RC5 software and migration checks

- Repeated all 219 Windows tests on [e0872d8](https://github.com/khisanthax/Klipper-MCP/commit/e0872d8dc0a22f09335fb7350824e43e6dd2b0c3) from a clean public clone. [Three-platform CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49035841470), Twine, uvx, isolated Codex, setup, repeat, upgrade and rollback passed. The targeted metadata correction yielded one version at every stage.
- [Regression review](REVIEW_REPORT.md#28--regression-and-rc4-migration-readiness) records 15 field read interfaces, three simulated operations, five ready profiles, the three recovered shutdowns, preserved cancellation and 25 simulated recoveries. Added migration evidence to the review, roadmap and matrix. No installed switch. Next verify the published assets and tag. [#6](https://github.com/khisanthax/Klipper-MCP/issues/6) · [#13](https://github.com/khisanthax/Klipper-MCP/issues/13).

## 2026-12-12T17:41-05:00 · Pass 27 · Package RC5

- From [7c43883](https://github.com/khisanthax/Klipper-MCP/commit/7c4388315a508ed749c0b3fbd26a1ea179b6c338), packaged Pass 26 source without changes to the tools. A wheel overlay advertised both versions. [Packaging review](REVIEW_REPORT.md#27--rc5-packaging) covers the targeted metadata fix, project version, Windows compiler and new rehearsal.
- Preserved all 219 passing Windows tests. Demo, dependency, lint and format checks passed. Updated release notes, setup, migration, distribution, tests, operations, matrix, roadmap and known issues. Next build in a clean clone and verify setup and rollback for [#6](https://github.com/khisanthax/Klipper-MCP/issues/6). No active switch or printer changes.

## 2026-12-12T17:15-05:00 · Pass 26 · Independent operational qualification

- Rechecked [5fa1e60](https://github.com/khisanthax/Klipper-MCP/commit/5fa1e60fbc77c330f7bf8fe20c70e70eabfe8ef6) from a clean public clone. Matched the saved read evidence to every required workflow and all 18 interfaces. Rechecked 22 installed files and 185 original data files. Kept the release, registrations and recovery data intact. The [operational report](docs/OPERATIONAL_QUALIFICATION.md) records installed limitations, fixes, cost, simulated recoveries and separate blockers.
- Corrected an interpreter mismatch in the first-call comparison. Confirmed fewer HTTP requests and visible diagnostic triggers. [Review and test totals](REVIEW_REPORT.md#26--independent-operational-qualification) show 219 Windows passes locally and on CI, 214 Ubuntu passes with five skips, 218 macOS passes with one skip. [All jobs passed](https://github.com/khisanthax/Klipper-MCP/actions/runs/49032809334). Updated README, operations, matrix, roadmap, known issues and review. Next obtain the [desktop test environments](https://github.com/khisanthax/Klipper-MCP/issues/10). Keep [release gates](https://github.com/khisanthax/Klipper-MCP/issues/6) open.

## 2026-12-12T17:11-05:00 · Pass 25 · Critical review

- Continued the [Pass 24 review](REVIEW_REPORT.md#25--critical-review) in the same change set. Fixed a repeated object read in transport, commands and discovery. Preserved valid commands on damaged pages, isolated malformed optional metadata, exposed untimed log gaps and retained trigger text. New failure cases are in [operational tests](tests/test_operational.py).
- 217 interim and 219 final Windows tests passed. Lint, format, dependencies, schema and catalog comparison, demo, 101 source reads and two loopback recovery runs passed. Updated architecture, operator notes, changelog, test plan, matrix, known issues, roadmap and review. Existing downloads are unchanged. Next check clean public sources and CI. [#6](https://github.com/khisanthax/Klipper-MCP/issues/6) and [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) remain open.

## 2026-12-12T17:11-05:00 · Pass 24 · Operational adoption

- From [85cd49d](https://github.com/khisanthax/Klipper-MCP/commit/85cd49d6ada4c2cccecd8e08d6e3adb8e1a6921d), verified two fresh native Codex sessions and all 18 interfaces. Installed RC4 completed 109 field reads. Added [loopback checks](scripts/operation_check.py) for three interfaces. Retained existing profiles, installation and recovery data. No live writes.
- [Short incident windows](REVIEW_REPORT.md#24--operational-adoption) missed three shutdowns. Two fixtures failed. Updated diagnostics, trends and tool descriptions. All four time-bounded outcomes were found with the patch and with the documented RC4 workaround. One interrupted job lacked an end time. Keep causal interpretation separate. Next check request duplication and continuity of partial results. [#5](https://github.com/khisanthax/Klipper-MCP/issues/5) · [#13](https://github.com/khisanthax/Klipper-MCP/issues/13).

## 2026-12-12T16:43-05:00 · Pass 23 · Installed RC4 field verification

- **Scope.** Followed [0bb68bd](https://github.com/khisanthax/Klipper-MCP/commit/0bb68bd283711557c8d6dcff1a78720f552d9992) with an authorized switch to [RC4](https://github.com/khisanthax/Klipper-MCP/commit/0c9a204e34c671d05fd15ad34caf9c9146cd1d7a). Two fresh Codex sessions using saved settings launched the installed interpreter and server, discovered all 18 tools, reached five real controllers and read the expected backup listings. Earlier sessions can retain their old process.
- **Checks.** [Field report](REVIEW_REPORT.md#23--rc4-post-installation-field-audit) covers profile integrity, SSH, archive and job history, command and loaded macro parity, both MMU types, companion checks and limitations. Median cold time through first status was 1.72 s versus 2.67 s previously. Warm medians were 255 and 257 ms respectively. Local software checks passed with 212 tests and the simulated demo. No runtime regression found or physical operation performed.
- **Recovery and next work.** Preserved the original program, data and settings. Verified shadow rollback. Updated the [migration guide](docs/MIGRATION.md#switch-and-rollback), test plan, review, capability matrix, known issues and roadmap. End older sessions before writing. Keep separate client mapping differences and pre-existing service faults under review. [Migration](https://github.com/khisanthax/Klipper-MCP/issues/13) is verified for the tested read scope. [Release readiness](https://github.com/khisanthax/Klipper-MCP/issues/6) remains open. Deployment details stay private.

## 2026-12-12T13:54-05:00 · Pass 22 · Published RC4 verification

- **Build.** [0c9a204](https://github.com/khisanthax/Klipper-MCP/commit/0c9a204e34c671d05fd15ad34caf9c9146cd1d7a) passed [Windows, Ubuntu and macOS CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49012251774). Published the [unsigned preview](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.4), compared all four public downloads and all 88 source paths, and repeated Windows setup, form, bad-file protection, client operations and uninstall from the download. The installed runtime completed 15,000 calls with 750 next-call recoveries. [Full report](REVIEW_REPORT.md#22--rc4-qualification).
- **Clients.** VS Code and four Windows CLI hosts invoked status and passed removal checks. The initial Claude launcher failed before startup. The platform binary passed. Cursor produced 18 schemas without invocation. The tested status cache file disappeared on removal. [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) stays open for account sessions, Claude Desktop and Windsurf.
- **Handoff.** Updated README, setup, distribution, test instructions, changelog, matrix, roadmap, known issues and review. Seek independent diagnostic labels and longer-duration evidence. [#6](https://github.com/khisanthax/Klipper-MCP/issues/6) still needs ordinary Windows shell acceptance, signing and licensing decisions and separately authorized physical verification. No migration, hardware contact, signing or PyPI upload.

## 2026-12-12T13:48-05:00 · Passes 19–21 · Diagnostics and practical reliability

- **Pass 19.** Starting at [2e4ad1d](https://github.com/khisanthax/Klipper-MCP/commit/2e4ad1d4c6284dbc19d0a257f131e42fa2d410f9), added 168 synthetic cases and scripts/diagnostic_check.py. Corrected noisy context, echoed commands, missed events and topic counts in fleet/diagnostics.py and workflows.py. On 48 later messages, 20 of 24 faults detected and one routine message flagged, versus six and six previously. Kept the misses in the [review](REVIEW_REPORT.md#19--diagnostic-evidence). Field accuracy remains unknown.
- **Pass 20.** Extended scripts/soak.py and CI. Corrected untrustworthy acknowledgements, stale connections and empty status in transport, actions, files and discovery. A development run recovered on all 2,500 next requests in 50,000 simulated calls. [Benchmark follow-up](https://github.com/khisanthax/Klipper-MCP/issues/5). No automatic retry.
- **Pass 21.** Updated installer and setup guidance, connection messages, profile validation, desktop and installed checks, progress and estimate handling. Reviewed architecture, operations, test plan, known issues, roadmap and capability matrix. 212 Windows tests passed after 13 setup and six additional review failures. All 18 tools and both catalogs retained. No live access, migration or license choice.
- **Next.** Verify RC4 in a clean build, test the available [desktop clients](https://github.com/khisanthax/Klipper-MCP/issues/10) and review [release readiness](https://github.com/khisanthax/Klipper-MCP/issues/6). Multi-day observation, field samples, desktop accounts, physical qualification, licensing and signing remain open.

## 2026-12-12T11:19-05:00 · Pass 18 · Verify the public RC3 download

- **Release and evidence.** Published [v1.0.0-rc.3](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.3) from [7b346be](https://github.com/khisanthax/Klipper-MCP/commit/7b346be0406b41bbdf17dcbecbacae19ed7e55f5) after [Windows, macOS and Ubuntu checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/48996248831). All four anonymous downloads matched. Compared 81 source files and repeated install, windowed profile save, lifecycle, simulated status and uninstall using the downloaded setup. No active installation change.
- **Findings.** The VS Code picker could disappear. Reopening MCP: List Servers restored the workflow. RC3 exposed 18 tools, reached both fixtures once and left zero matching tools after removal. The Windows bundle passed 1,000 calls and 50 recovery cycles. Closed the scoped [camera simulation](https://github.com/khisanthax/Klipper-MCP/issues/4) and [benchmark](https://github.com/khisanthax/Klipper-MCP/issues/5) issues. [Full report](REVIEW_REPORT.md#18--published-preview-verification).
- **Handoff.** Updated README, distribution links, setup, operations, release notes, tests, roadmap, matrix and known issues. Continue [desktop verification](https://github.com/khisanthax/Klipper-MCP/issues/10) and [release acceptance](https://github.com/khisanthax/Klipper-MCP/issues/6). Real account access, shell integration, longer field tests, hardware acceptance, signing and licensing remain open. No migration, physical activity or package index upload.

## 2026-12-12T11:13-05:00 · Passes 15–17 · Desktop, first use and failure recovery

- **Pass 15.** Audited the downloaded RC2 bundle after [7cb3559](https://github.com/khisanthax/Klipper-MCP/commit/7cb35593913eefc8c7a86c399caac7f1dd6c103a). The first editor session found a stopped server. Added scripts/desktop.py, corrected first-save guidance in installer/gui.py and extended scripts/windows_check.py. VS Code discovered 18 tools, called both fixture printers and removed cleanly. Cursor discovered 18 schemas without invocation. [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) remains open.
- **Pass 16.** Seven failures in tests/test_desktop_review.py became seven passes. Corrected staged data status, credential isolation, rejected reload cleanup, recorder parsing and timestamp offsets in the manager, transport, server and diagnostics. 161 total passes. No migration or printer access.
- **Pass 17.** Three additional failures led to camera and fallback error fixes in fleet/files.py and fleet/discovery.py. Added tests/test_service_recovery.py and scripts/soak.py. Corrected an unread request body in the simulator. 164 tests passed. 1,000 calls recovered from 50 induced outages. Ten keyword cases retained two false positives and one miss. See [review](REVIEW_REPORT.md#17--failure-and-recovery-qualification), [#4](https://github.com/khisanthax/Klipper-MCP/issues/4) and [#5](https://github.com/khisanthax/Klipper-MCP/issues/5).
- **Next.** Qualify the RC3 build, isolated wheel and installer on the corrected source. Updated the matrix, roadmap, architecture, known issues and beginner, client, test and migration guides. Signed-in applications, overnight testing, physical acceptance, licensing and signing remain open.

## 2026-12-12T10:25-05:00 · Pass 14 · Verify the release from public downloads

- **Objective and work.** Released [v1.0.0-rc.2](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.2) from [1ea0764](https://github.com/khisanthax/Klipper-MCP/commit/1ea076425675dc376832d30185792cd36d797e13). Updated scripts/windows_check.py, README, illustrated guide, distribution instructions, test plan, roadmap, capability matrix, known issues, changelog and review. Closed [#11](https://github.com/khisanthax/Klipper-MCP/issues/11), [#12](https://github.com/khisanthax/Klipper-MCP/issues/12) and [#13](https://github.com/khisanthax/Klipper-MCP/issues/13).
- **Findings and improvements.** The source scanner flagged generated setup.cfg. Verified the egg metadata separately. Raw-blob comparison failed on PowerShell line endings. Repeated against Git archive and checkout bytes. Replaced a console-only GUI check with windowed profile creation, repeat install and byte comparison after uninstall.
- **Results.** [Hosted checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/48990670706) passed 154 Windows, 153 macOS and 151 Ubuntu tests with one and three platform skips respectively on macOS and Ubuntu. Wheel and uvx status passed on all three. Four anonymous downloads, checksums and 77 source files matched. The downloaded installer repeated setup, launched both tabs, retained the test profile and returned both simulated jobs. No new hardware claims.
- **Next step and blockers.** Test individual native desktop sessions for [#10](https://github.com/khisanthax/Klipper-MCP/issues/10). Stable release still needs hardware, camera and benchmark evidence. Distribution is unsigned. No PyPI upload or license decision. The private deployment remains unchanged.

## 2026-12-12T10:18-05:00 · Pass 13 · Packaged migration and client qualification

- **Objective.** Review [a12f4db](https://github.com/khisanthax/Klipper-MCP/commit/a12f4db943a0550d80f2f671c3ef0195d911d49d) and [#10](https://github.com/khisanthax/Klipper-MCP/issues/10). Added migration modules, registration data binding, scripts/native.py, two-process and migration tests, licensing and packaging guides. Updated setup, architecture, review and project records. Closed [#2](https://github.com/khisanthax/Klipper-MCP/issues/2).
- **Findings.** Added the old history defaults to the staged copy only. Identified one local path match as the generated uninstall record. No build path in shipped files. Verified Gemini removal independently.
- **Evidence.** 151 to 154 passing locally. A conflicting write and a stale digest were rejected while reads remained available. Four native CLI hosts read two synthetic jobs and confirmed removal. Windows installation, repeat and uninstall passed. Verified 185 files, 158 indexed entries, five profiles, four history reads, 18 tool argument sets and shadow rollback. Original deployment unchanged.
- **Next.** Verify assets and hosted results under [#11](https://github.com/khisanthax/Klipper-MCP/issues/11), [#12](https://github.com/khisanthax/Klipper-MCP/issues/12) and [#13](https://github.com/khisanthax/Klipper-MCP/issues/13). Desktop verification, signing and licensing remain open.

## 2026-12-12T10:09-05:00 · Pass 12b · Recheck discovery, editor and packaging

- **Scope.** Reviewed [bd4f159](https://github.com/khisanthax/Klipper-MCP/commit/bd4f159df32af3e2b64b982affaf30dc040b2c2d), [#2](https://github.com/khisanthax/Klipper-MCP/issues/2) and [#11](https://github.com/khisanthax/Klipper-MCP/issues/11). Updated fleet commands and history, editor and profile validation, Windows build and notices, screenshot checks, tests and continuity records. Added [first-run guide](docs/QUICKSTART.md) with two reviewed synthetic screenshots.
- **Findings.** Filled the object-only gap even when all other sources have results. Fixed a skipped Tk session, remote home path quoting and config entry validation. Kept screenshots of real equipment prohibited.
- **Evidence.** Three hosted wheel and uvx tests passed. Local baseline 148 passed with a Tk skip. After corrections 151 passed with no skips. Demo, lint, format and dependency checks passed. The private server returned five readable statuses, command lists and PAUSE inspections. Screenshot discovery was simulated. No live changes.
- **Next.** Verify final installer, native invocation and migration parity under [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) and [#13](https://github.com/khisanthax/Klipper-MCP/issues/13). Licensing and supervised hardware acceptance remain open.

## 2026-12-12T10:04-05:00 · Pass 12 · Native clients, printer editor and distribution

Base `ef82920`. Added installer/editor.py, profiles.py, Windows packaging and test scripts, wheel metadata, desktop tabs, catalog lookup, tests and a third CI OS. Reviewed [#10](https://github.com/khisanthax/Klipper-MCP/issues/10), [#11](https://github.com/khisanthax/Klipper-MCP/issues/11) and [#12](https://github.com/khisanthax/Klipper-MCP/issues/12). Fixed the missing Tk DLL and selected the real Windows CLI executable. Four native status paths reached synthetic printers. Gemini removal needs an independent check. 139 before, 148 passed and one GUI skip after, 10/10 editor tests alone. Setup and uninstall, wheel and uvx checks passed. Updated workflow, evidence and release records. Next verify migration and packaging on clean installations.

## 2026-12-12T09:55-05:00 · Pass 11 · Firmware evidence and shared writes

Base `1af7506`. Extended fleet/commands.py, discovery, transport, file operations, server routes and settings locking. Added tests/test_variants.py for [#2](https://github.com/khisanthax/Klipper-MCP/issues/2) and [#12](https://github.com/khisanthax/Klipper-MCP/issues/12). The rejected-batch and cross-process cases were missing. Fixed a Windows child lifecycle test and busy exception regression. 129 baseline, 138/139 initially, 139 passed after correction. Demo, static and dependency checks passed. Updated architecture, tests, matrix, roadmap, issues, changelog and review. Next check native clients, packaging and the [printer editor](https://github.com/khisanthax/Klipper-MCP/issues/11). No hardware writes.

## 2026-12-12T09:27-05:00 · Pass 10 · Public release and handoff

- **Objective and work.** Published [v1.0.0-rc.1](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.1) from [1df083b](https://github.com/khisanthax/Klipper-MCP/commit/1df083b2af6fc458874c8068344b05527ca6997f). Updated README, ROADMAP, CAPABILITY_MATRIX, CHANGELOG, KNOWN_ISSUES, REVIEW_REPORT and this log. Closed [#1](https://github.com/khisanthax/Klipper-MCP/issues/1), [#9](https://github.com/khisanthax/Klipper-MCP/issues/9) and the [public preview milestone](https://github.com/khisanthax/Klipper-MCP/milestone/1).
- **Findings and rationale.** Rechecked the corrected removal path on the separate checkout after a fast-forward. Removing the remaining synthetic registrations left the Git working tree clean. The milestone summary lagged the issue state. Verified both direct records and the open list. Retained prerelease status because physical actions and several native clients still lack acceptance evidence.
- **Tests and verified scope.** [CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/48985237700) passed 129 Windows tests and 127 Ubuntu tests with two environment skips. Independent Windows checkout passed 129. All 24 anonymous review checks matched. The release page, metadata, tag and source ZIP returned HTTP 200 without credentials. Verified 54 archive paths and six file contents. SDK recipes and the verified native status calls used two simulated printers. No new physical results.
- **Next milestone.** [Compatibility and qualification](https://github.com/khisanthax/Klipper-MCP/milestone/2). Begin with missing-registry firmware fixtures in [#2](https://github.com/khisanthax/Klipper-MCP/issues/2). Extend native invocation evidence under [#10](https://github.com/khisanthax/Klipper-MCP/issues/10). Physical acceptance, camera reliability, labeled diagnostics, broader platform checks and licensing remain open. ChatGPT tunnel research is optional. No connection is active.

## 2026-12-12T09:24-05:00 · Pass 9 · Fresh installation and native removal

- **Objective and work.** Audited [3cc3f5a](https://github.com/khisanthax/Klipper-MCP/commit/3cc3f5a7d4e5e2f69326fb09f46f2309b060f02b) in an anonymous Windows clone with a disposable home. Updated installer/settings.py, tests/test_clients.py and the test, review, capability, issue, release and roadmap records for [#9](https://github.com/khisanthax/Klipper-MCP/issues/9).
- **Failures and fixes.** Native removal failed for a lone Codex entry. TOML omitted an implicit parent and the integrity guard preserved the previous file. Handle implicit parents separately. Fixed a malformed line-break fixture and a subsequent inline-table method error. Added regression coverage for all targets.
- **Evidence.** Clean setup registered all nine targets. Changing and removing only Cursor and Windsurf preserved the others. 119 tests passed in the clean clone. [Baseline hosted checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/48984853387) passed 119 Windows and 117 Ubuntu with two skips. All ten focused cases and the expanded 129-test suite passed locally. Four real CLI lists confirmed removal. Codex read both synthetic jobs with 18 tools available. No printer changes.
- **Remaining checks.** Verify final hosted results, release archive and public links for [#1](https://github.com/khisanthax/Klipper-MCP/issues/1). Remaining native checks are recorded in [#10](https://github.com/khisanthax/Klipper-MCP/issues/10). No hardware or ChatGPT tunnel qualification claimed.

## 2026-12-12T09:20-05:00 · Pass 8 · Settings integrity and schema portability

- **Scope and reason.** Audited [c943ce1](https://github.com/khisanthax/Klipper-MCP/commit/c943ce1920ecb9eb348f52e0e9c7dce0870feee7) for [#9](https://github.com/khisanthax/Klipper-MCP/issues/9). Changed installer settings, client and CLI modules, server.py, pyproject.toml, tests/test_clients.py, docs/CLIENTS and the compatibility, notices, test, review, roadmap, issue and release records.
- **Problems and fixes.** Reused the configured shared path, preserved inline comments through nested edits, tightened recognition of other installs and cleaned failed temporary writes. Inspector flagged untyped JSON, including intermediate attempts with unconstrained array items, a recursive type and a multi-type declaration. Separate alternatives preserved object, array, scalar and null inputs.
- **Evidence.** 24/24 anonymous checks matched. [CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/48984518527) passed 115 Windows and 113 Ubuntu tests with two skips. The expanded local suite passed 119. Inspector strict listing returned all 18 without warnings. Actual status invocation returned both synthetic jobs. No hardware writes.
- **Remaining work.** Clone the next revision without credentials, run setup and lifecycle checks under a temporary home, review hosted checks and qualify the [preview](https://github.com/khisanthax/Klipper-MCP/issues/1). Other native app sessions and ChatGPT remain [#10](https://github.com/khisanthax/Klipper-MCP/issues/10).

## 2026-12-12T09:16-05:00 · Pass 7 · Shared installation and native probes

- **Objective and changes.** Extend [df662c3](https://github.com/khisanthax/Klipper-MCP/commit/df662c378b37888e61776da2f64816ff0b69687f) for [#9](https://github.com/khisanthax/Klipper-MCP/issues/9). Added installer/, install.py, docs/CLIENTS.md and tests/test_clients.py. Updated install.ps1, server description, dependency declarations, demo and review scripts, README and the governance and evidence documents. One interpreter, server and profile file serve all selected clients.
- **Findings and fixes.** Replaced the Codex-only setup assumption with reversible per-user entries. Separated detection, registration, native listing, SDK checks and native invocation. Initial Claude and Gemini trust checks blocked connection. Retested in a disposable directory. Gemini provider and environment probes failed. A separate trusted list reported connected. No personal settings or printer controls changed.
- **Tests and capabilities.** [Previous CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/48983162487) passed both jobs. 86 baseline tests grew to 115 passing locally, including GUI control interaction and nine real SDK launches. Codex and Inspector listed 18 tools and read both simulated jobs. Claude Code requested the tool list. Copilot CLI loaded its settings. Dependency and format checks passed.
- **Blockers and next step.** Audit Inspector's JSON body warning, settings preservation and clean installation. [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) tracks native platform gaps. Desktop qualification, optional tunnel authorization and [physical acceptance](https://github.com/khisanthax/Klipper-MCP/issues/3) remain separate.

## 2026-12-12T09:03-05:00 · Pass 6 · Independent checkout and publication audit

- **Objective and work.** Verify the [public import 871a55f](https://github.com/khisanthax/Klipper-MCP/commit/871a55f6dc644599eefcf7bee57cca8a535d9230) independently of the development checkout. Updated .github/workflows/test.yml, tests/test_public.py, README, TEST_PLAN, CHANGELOG, ROADMAP, KNOWN_ISSUES, CAPABILITY_MATRIX and REVIEW_REPORT. Added a development pointer to the separate deployment records. No runtime migration.
- **Findings and decisions.** The initial credential-free HTTP check returned 19/20 successful checks. One raw README request briefly returned 404. The exact revision, branch and HEAD URLs subsequently returned matching bytes. All four requested review pages returned 200. A clean unauthenticated clone passed installation and the two-profile demo. GitHub warned that the initial Actions targeted a deprecated Node runtime. Pin updated checkout and Python setup action revisions, fetch all history and run the history scanner in CI. Added checks for private outputs and drift between the tool list and documentation.
- **Evidence.** [Initial CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/48982857647) passed 84 Windows tests and 83 Linux tests with one intentional Windows-only skip. The anonymous Windows checkout passed 84. The expanded suite passed 86 locally. Both synthetic profiles were read successfully. No live writes or new hardware claims.
- **Next step and blockers.** Verify the updated CI jobs and preview before closing [#1](https://github.com/khisanthax/Klipper-MCP/issues/1). The current hardware and platform gaps remain in [#3](https://github.com/khisanthax/Klipper-MCP/issues/3) and [#6](https://github.com/khisanthax/Klipper-MCP/issues/6).

## 2026-12-12 08:59 −05:00 · Pass 5 · Prepare the public review preview

- **Objective and work.** Preserve the implemented server independently of private deployment history. Reviewed all three original commits and private governance. Prepared a fresh tree with server.py, fleet/, scripts/, tests/, reference catalogs, README, governance, project records, operator guide and a Windows and Linux workflow.
- **Findings and decisions.** Historical inventory and default host selections could disclose personal data. Replaced defaults with profile options, moved generated field evidence under ignored local storage and reviewed licensing. Kept the source unlicensed pending an owner decision. Excluded deployment files, identifiers and logs. A real stdio child now demonstrates two temporary synthetic profiles.
- **Evidence.** Baseline 79 tests. The new isolated Windows checkout passed 84 tests and pip check. The loopback demonstration discovered 18 tools, one idle machine and one job at 25% with a 900-second estimate. No hardware was accessed for these tests.
- **Gaps and next step.** Check the full public diff, publish, verify anonymous access and review both CI jobs. Physical controls remain simulated. Track publication in [#1](https://github.com/khisanthax/Klipper-MCP/issues/1), follow-up readiness in [#6](https://github.com/khisanthax/Klipper-MCP/issues/6). Predecessor snapshot 3555a47. Public import hash will be recorded after creation.

## 2026-12-12 08:16:35 −05:00 · Pass 4 · Recovery audit

- **Objective and work.** Review disconnected controllers, partial backups, duplicate reads and journal errors. Changed fleet/files.py, fleet/diagnostics.py, discovery, tests/test_qualification.py and installation evidence.
- **Findings and decisions.** An offline controller blocked disk inspection. Active captures fetched files twice. A stricter service check failed when an account could not read system journals. Added explicit fallback reporting, one-pass active capture and optional use of existing noninteractive journal access. No account permissions changed.
- **Evidence.** 76 tests before, 79 afterward in both environments. Final read checklist passed 163 checks across five machines. Verified 79 active file hashes. A new Codex thread discovered 18 tools. No live control action was tested.
- **Gaps and next step.** Preserve the distinction between simulated commands and physical acceptance. Produce a sanitized release record. Revision 3555a47 includes passes 3 and 4. Follow-up [#3](https://github.com/khisanthax/Klipper-MCP/issues/3).

## 2026-12-12 08:16:35 −05:00 · Pass 3 · Client and installation qualification

- **Objective and work.** Revisit compatibility, handler syntax and installation. Updated fleet/transport.py, server.py, install.ps1, scripts/installed.py, scripts/qualify.py, the Codex smoke test and qualification tests.
- **Findings and decisions.** The first SDK subprocess run failed SSH and archive access on four profiles. OpenSSH exited 255 because a Windows environment variable was missing. Supplied it only for the child process. Added class-based handler inference and typed MCP responses. Preserved existing timeout choices.
- **Evidence.** 68 tests before, 76 after. A separate SDK process and a Codex thread exercised live status and recovered host reads. No physical control qualification.
- **Gaps and next step.** Recheck offline access and partial backups. Shared recording revision 3555a47 after 8ef89f5. Follow-up [#6](https://github.com/khisanthax/Klipper-MCP/issues/6).

## 2026-12-12 08:03:50 −05:00 · Pass 2 · Technical review

- **Objective and work.** Improve correctness, evidence and efficiency. Changed fleet/actions.py, diagnostics, files, discovery, workflows, server.py, tests/test_review.py and benchmark scripts.
- **Findings and decisions.** Found incorrect multi-ID queue encoding, possible concurrent edits, optional include handling, oversized logs and failed camera responses. Added comma-separated IDs, serialized writes, original-file checks, filtered summaries, an alternate camera option and trends.
- **Evidence.** 34 tests before, 68 after. Simulated shortcuts, uncertain outcomes and MCP dispatch. Field reads verified available snapshots and archive history. First warm status sample measured 299 ms versus 700 ms for the previous utility. The later sample is preserved in [REVIEW_REPORT.md](REVIEW_REPORT.md).
- **Gaps and next step.** Reproduce installation and transport behavior in a separate environment. Revision 8ef89f5 after d07fb5c. Follow-ups [#4](https://github.com/khisanthax/Klipper-MCP/issues/4) and [#5](https://github.com/khisanthax/Klipper-MCP/issues/5).

## 2026-12-12 08:00:22 −05:00 · Pass 1 · Standalone implementation

- **Objective and work.** Replace repetitive per-printer investigations with a local MCP. Created server.py, transport, discovery, actions, file and diagnostic modules, test fixtures, generated references and initial governance.
- **Findings and decisions.** Earlier tooling missed an active instance. Addresses could identify the same printer twice. Historical controller records could be stale. Counted distinct profiles, queried the live controller, combined command sources and used Moonraker with optional SSH.
- **Evidence.** No previous MCP suite. 34 automated tests passed. Codex discovered 17 tools and queried five real machines. HTTP, subscriptions, jobs, macros, mesh responses, logs and configuration reads worked. State changes were simulated.
- **Gaps and next step.** Investigate incomplete registries, command semantics, races, token cost and controller differences. Predecessor work d07fb5c. Follow-up [#2](https://github.com/khisanthax/Klipper-MCP/issues/2).
