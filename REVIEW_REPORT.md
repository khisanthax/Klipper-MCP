# Implementation and publication review

This is a record of repeated technical self-review. Historical read evidence came from a separate deployment. Public CI and the loopback demo supply repeatable software evidence. An external human audit and physical write qualification have not been performed.

## Original development passes

### 1 · Implementation

**Scope and baseline.** Compared existing utilities and multiple machine profiles with the command, telemetry, configuration, MMU and administration requirements. The previous utility covered four machines and specialized read workflows. No MCP test baseline existed.

**Findings and fixes.** An additional active instance had two URLs. Historical filament records conflicted with live controllers. One firmware omitted the normal command registry. Used one profile per instance, merged help and loaded macros with registered names and separated feed evidence from inventory assignment. Built a standalone stdio server.

**Result.** 34 automated tests passed. Codex discovered 17 tools and read five machines. Active include captures totaled 79 files. Diagnostic size, parameter discovery, races and interrupted command handling needed review.

### 2 · Technical review

**Scope and baseline.** Rechecked 34 passing tests against request encoding, controller variation, configuration updates, archive history, error isolation and response size.

**Findings and fixes.** Multi-ID queue deletion needed comma separation. Parallel writes needed serialization and detection of competing edits. Optional globs could resemble missing files. Some reports were oversized and one camera proxy failed. Corrected request formatting, split optional and required includes, added local checks, reduced summaries, supported alternate camera sources and added loaded comparisons, verification and trends.

**Result.** 68 tests passed and tool count reached 18. Field snapshots worked on five profiles using available sources. The original camera path remained unreliable. Installed command signatures and cross-environment startup needed qualification.

### 3 · Installation and independent client qualification

**Scope and baseline.** Revisited the upstream interfaces, the 68-test suite, a separate environment, client negotiation, optional SSH and installed-source discovery.

**Findings and fixes.** The first subprocess qualification failed both SSH and history on four profiles. Windows OpenSSH exited 255 when the minimal client environment omitted PROGRAMDATA. Added a scoped subprocess fallback. Learned a second controller handler format, separated scalar hints from unknown expressions, verified structured return schemas and made timeout additions idempotent.

**Result.** 76 tests passed. A new client exercised discovery and live reads. Partial restores and a journal failure still warranted more scrutiny. This client test was independent of the original server process.

### 4 · Recovery audit

**Scope and baseline.** Rechecked 76 tests, offline Klippy, file reads, partial backups and journal evidence.

**Findings and fixes.** Disk inspection needed a fallback for a disconnected controller. Backup read the same file twice. A stricter service check then exposed insufficient journal access on one profile. Marked assumed entries, eliminated duplicate active-file reads and supported a fixed noninteractive journal read where existing permissions allowed it. No host permissions were changed.

**Result.** 79 tests passed in two environments. The final predecessor read run passed 163 checks across five profiles, including the optional SSH and archive checks on four. All 79 captured file hashes matched. A status check from a new Codex process succeeded. Control tests remained simulated.

## Historical performance evidence

The [aggregate sample](docs/benchmark.json) records five status comparisons and three diagnostic comparisons. HTTP calls count workstation requests. Timing includes response parsing. Each workflow took one user-facing call. The baseline launched a new Python process while the MCP reused a running stdio session. The MCP startup took 1,586 ms separately. Each diagnostic also used one SSH request.

| Workflow | Median ms | HTTP requests | Estimated compact tokens |
| --- | ---: | ---: | ---: |
| Earlier status utility, four profiles | 652 | 8 | 373 |
| MCP status, five profiles | 392 | 5 | 507 |
| Earlier tool-change report | 956 | 5 | 6,527 |
| MCP tool-change report | 307 | 10 | 3,813 |

The first MCP diagnosis used 13 HTTP calls before caches warmed. The broader status payload cost more tokens. Estimates use compact JSON and o200k_base without envelopes, schemas or prompts. All 23 comparable state pairs agreed. These comparisons measure state agreement and timing, not causal accuracy. There was no labeled field failure set. The historical utility and deployment are not public prerequisites.

## Public preparation

### 5 · Privacy and portability

**Scope and baseline.** Inspected the three historical source revisions, operator documentation, generators, test data, dependency metadata and upstream references. The predecessor suite had 79 passing tests.

**Findings and fixes.** Historical inventories could identify individual equipment. Some scripts embedded profile choices, produced field reports in documentation or relied on a specific Git mirror. Started independent history, moved generated field results into ignored storage, made archive and benchmark profiles configurable, replaced machine examples with reserved domains and added a loopback demo. Limited generated defaults to scalar facts and labels. Kept the project's license undecided.

**Result.** 84 tests passed in the new Windows environment. The demo listed 18 tools and returned the expected synthetic job state and progress. Dependency checks passed. Publication and remote CI are tracked by [#1](https://github.com/khisanthax/Klipper-MCP/issues/1).

### 6 · Independent checkout and publication audit

**Scope and baseline.** Reviewed the initial public import 871a55f, its index, documentation links, SSH defaults, credential-free HTTP responses and a clean clone. The local baseline was 84 tests.

**Findings and fixes.** One initial raw README fetch returned 404. The exact commit was readable and subsequent branch, full-ref and HEAD retries returned the expected bytes. The repository and four mandatory review pages returned 200. The [initial CI run](https://github.com/khisanthax/Klipper-MCP/actions/runs/48982857647) passed both operating systems but warned about deprecated action runtimes. Pinned newer checkout and Python setup revisions and enabled full-history scanning. Added checks for accidental field output and undocumented MCP tools.

**Result.** A credential-free checkout installed and passed 84 tests on Windows. Hosted checks passed 84 on Windows and 83 on Linux with one intentional skip. The enhanced local suite passed 86. These checks establish software behavior under simulation. Hardware outcomes, causal accuracy and general firmware parity remain open.

## Shared client distribution

### 7 · Integration design and implementation

**Scope and baseline.** Reviewed governance, the Windows bootstrap, runtime paths, vendor configuration and the 86-test baseline. Codex was the only registration target. Its CLI dependency and global settings assumptions prevented an independent install.

**Corrections.** Added an environment bootstrap, Tk and command-line managers, per-client detection, isolated backups and settings-preserving edits. Added launch checks using synthetic profiles for each generated entry. Kept all 18 server tools in the same implementation. [Client instructions](docs/CLIENTS.md) describe configuration and optional tunnel research.

**Evidence and omissions.** 20 initial lifecycle and GUI cases passed. Nine additional SDK launches brought the full Windows suite to 115 passing. Both simulated jobs were read. Codex and Inspector also performed native calls. Claude Code and Gemini initially declined to start from an untrusted folder. A temporary test workspace resolved this. An attempted Gemini session without provider configuration failed. A separate probe rejected instrumentation and failed provider initialization. The successful list command only established connectivity. Copilot CLI read the entry. Inspector strict mode reported one unconstrained JSON body schema warning. Review that contract and installer edge cases next. No desktop or tunnel acceptance is implied.

### 8 · Settings and tool schema audit

**Scope and baseline.** Rechecked the registration lifecycle, privacy, updates, concurrent writers, JSONC notes, existing client policies and generic RPC access at c943ce1. [Hosted checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/48984518527) passed 115 on Windows and 113 on Ubuntu with two environment skips. Anonymous review returned 24 of 24 matching pages and resources.

**Findings and corrections.** An update could discard comments inside the selected entry. A new session could revert the suggested path to the default. Splice only changed keys, retain nested comments and reuse one unambiguous existing profile location for the current checkout. Tightened alternate-install recognition and temporary file cleanup. A failed replacement leaves the prior settings intact.

Inspector warned about an unrestricted JSON body. A plain Python union moved the warning to array items. A recursive JSON type left an empty schema definition. A multi-type array triggered a dialect warning. Declaring separate `anyOf` alternatives fixed strict discovery while retaining every JSON input category.

**After review.** 119 local tests passed. Inspector 2.13.0 listed 18 tools without strict warnings and invoked the simulated status successfully. Demo, lint, format and dependency checks passed. A fresh installation and final hosted checks remain. Desktop sessions, hardware changes and a tunnel remain outside this evidence.

### 9 · Independent installation and removal audit

**Scope and baseline.** Cloned 3cc3f5a anonymously into a new Windows directory with spaces. Installed locked dependencies with the PowerShell bootstrap under an isolated environment. Registered eight named targets and a custom JSON path, repeated Codex setup, changed only Cursor and Windsurf and removed those two. Verified the other clients survived. The demo passed and the fresh clone passed 119 tests. [CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/48984853387) passed 119 on Windows and 117 on Ubuntu with two skips.

**Missed case.** The first four-CLI removal audit failed on Codex even though neighboring-entry tests passed. Removing its only child also removed an implicit TOML table. The integrity check rejected the resulting empty file and retained the original settings. Allow only this implicit empty parent to disappear. An initial extra fixture used escaped line breaks and failed one of ten focused cases. Corrected the fixture. A manual inline-table check then exposed a missing method on that table type. Protected the type check and added an inline regression.

**After review.** 10 focused cases passed. The expanded suite passed 129 locally. The Codex, Claude Code, Gemini CLI and Copilot CLI native list commands all returned successfully without the removed entry. Codex again discovered 18 tools and read the synthetic jobs. Lint, formatting, dependencies and demo passed. Recheck hosted results and public artifacts before closing the milestone. Native calls beyond the verified rows, optional tunnel qualification and supervised physical actions remain open.

### 10 · Release verification

**Scope and baseline.** The installation audit had identified an omission in the 119-test baseline. Rechecked the corrected source at [1df083b](https://github.com/khisanthax/Klipper-MCP/commit/1df083b2af6fc458874c8068344b05527ca6997f) after a fast-forward of the independent checkout. Removed all remaining synthetic registrations using the installed CLI. Verified the Git working tree remained clean.

**Results.** [Release workflow](https://github.com/khisanthax/Klipper-MCP/actions/runs/48985237700) passed 129 tests on Windows and 127 on Ubuntu. The two skips covered Windows-specific OpenSSH behavior and a Tk session requiring a display. The independent Windows installation passed 129 tests. The anonymous public check matched all 24 resources. The [published source preview](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.1) resolved to the tested commit. Its 54 file paths matched the Git tree. The README, client guide, server, registration editor, client tests and logbook also matched byte for byte.

**Findings and follow-up.** No additional runtime defect was observed. After closing #1 and #9, the milestone's aggregate counters still reported two open items. Both direct issue records showed closed and the open issue list excluded them. Verified the individual issue records before closing the milestone. Keep the [remaining qualification issues](https://github.com/khisanthax/Klipper-MCP/milestone/2) visible. This is a prerelease. Further hardware acceptance and native client checks have separate evidence requirements.

### 11 · Firmware evidence and shared writes

Baseline 129 on Windows, with both [hosted jobs](https://github.com/khisanthax/Klipper-MCP/actions/runs/48985581070) passing. For [#2](https://github.com/khisanthax/Klipper-MCP/issues/2) the earlier fixture covered a missing field only. A rejected batch discarded useful help and macros. Retry independent reads of missing sources, normalize list and mapping registries, report disagreements and object-only macros, preserve unknown signatures and identify dynamic references. Check direct extension hints ahead of local inference. Inspecting an absent runtime object no longer loses its definition. Unlisted native scripts were dispatched on a simulator.

For [#12](https://github.com/khisanthax/Klipper-MCP/issues/12) a process-local lock left a second host free to overwrite the same file. Guard cooperating writers by endpoint across processes and retain the expected digest and verification. The initial crash fixture killed a Windows launcher instead of its child. Use a direct interpreter for the lock holder. The first suite then failed one of 139 because busy errors escaped the transport failure contract. Restored that contract. All 139 passed, including concurrent reads, a second printer, forced lock release and stale writes. Lint, formatting, dependencies and demo passed. No new field observations. Aliases, non-cooperating editors and firmware internals remain outside this model.

### 12 · Native clients, printer editor and distribution

Started from 139 passing simulations and [two green jobs](https://github.com/khisanthax/Klipper-MCP/actions/runs/48988344414). Real Claude Code, Gemini CLI and Copilot CLI processes used temporary per-user registrations and synthetic loopback provider responses. Each offered the qualified status tool, invoked it, issued two fixture queries and returned both expected jobs to the provider. Codex app-server independently discovered 18 and called status. An initial Claude launcher stub was incompatible. Used the platform executable. Gemini's post-removal command was parsed as a prompt and its auxiliary JSON generation failed. Do not count that as renewed removal evidence. No model service or printer writes were needed. Desktop AI hosts remain open in [#10](https://github.com/khisanthax/Klipper-MCP/issues/10).

The prior installer required source tools. Added a Windows offline payload, printer controls, backups and stale edit detection. The first isolated runtime failed to import Tk. Included its zlib dependency. Installed and repeated in an empty directory, constructed Tk, exercised registration, SDK discovery and status, then uninstalled and verified retained data. The smoke suppressed shell integration. Tested a source distribution, wheel and isolated uvx launch. 148 Windows tests passed with one Tk skip in the combined run. All ten editor tests passed independently. Demo, lint, format, history and dependencies passed. Next audit assets and migration and collect platform evidence. No public index upload, code signature or license decision.

### 12b · Independent checks of discovery, packaging and both tabs

Reviewed bd4f159 and all thirteen project issues. The [hosted baseline](https://github.com/khisanthax/Klipper-MCP/actions/runs/48989159124) passed 149 Windows, 148 macOS and 146 Ubuntu tests. The wheel launched with uvx on all three. Locally the second fresh Tk interpreter failed to load tk.tcl, silently skipping one of the GUI tests. Reused a session interpreter with isolated windows. A controller could expose a macro only in the object list even with other sources populated. Included that list on catalog refresh, tested the runtime-only case and fixed home-relative repository paths for configuration history. Checked relative config entry paths, installer notices and update behavior. Captured real Windows tabs against a disposable settings tree and a loopback simulator. Only their reviewed hashes pass the publication check.

The revised local suite passed 151 with no skips. Dependency, lint, format and two-printer demo checks passed. The private MCP also returned five readable statuses, catalogs and PAUSE inspections. No hardware write or configuration switch occurred. Recheck native clients and installation against the final payload.

### 13 · Native client, concurrency and migration audit

**Baseline and omissions.** [a12f4db checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/48989692400) passed 151 Windows, 150 macOS and 148 Ubuntu tests. Each launched the wheel via uvx. The old tests lacked an actual two-client race. Two real MCP processes now hold a simulated upload, query fresh status, reject contention and reject a subsequent stale hash. The loopback printer received exactly one upload.

**Findings and fixes.** A plain profile copy lost the predecessor's hardcoded archive routes. Read only recognized literal defaults, preserve the original file and bind backup storage to the candidate. A scan flagged one local path in the generated Windows uninstall record. The installed application matched the wheel. No build-user path was detected in the payload. Replaced the ambiguous Gemini removal command with a native list.

**Results.** 154 tests passed locally. Standalone setup, repeat install, Tk, registration, status and uninstall passed with a system-only PATH. Four real CLI hosts discovered and invoked status on two simulated printers and confirmed removal. Local responses stood in for remote model services. The migration rehearsal checked 185 files and 158 indexed entries. All five profiles matched the predecessor on status availability, command coverage, macro names, an inspected macro body, objects, controller and backup IDs. Four configured archive reads and 18 tool argument sets matched. A shadow update and rollback retained the original settings bytes. No deployment switch or hardware writes. Recheck public release assets and the new hosted tests next.

### 14 · Release qualification

**Scope and baseline.** Built from an anonymous checkout of [1ea0764](https://github.com/khisanthax/Klipper-MCP/commit/1ea076425675dc376832d30185792cd36d797e13) after 154 tests passed locally. [Hosted checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/48990670706) passed 154 on Windows, 153 on macOS and 151 on Ubuntu. The Windows-specific SSH check skipped on the other two systems. Ubuntu also skipped two Tk display tests. All three launched the wheel with uvx and invoked status against two synthetic profiles.

**Problems and corrections.** A source-package inspection initially rejected setup.cfg. The file contained only setuptools egg metadata. Verified that content explicitly without relaxing the repository privacy rules. The first source ZIP comparison failed on install.ps1 because raw Git blobs have LF endings and the declared checkout uses CRLF. Compared against Git archive output and the clean checkout. All 77 files matched. The original Windows smoke checked Tk through console Python and used a hand-written profile. Updated it to launch pythonw, open both tabs, use the Save printer button and reuse the default user data location after reinstallation.

**Results.** Twine strict checks passed. Inspected 26 wheel and 33 source-package members. Verified the release page, tag, four downloads and SHA-256 records without credentials. The actual [downloaded setup](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.2) passed installation, repeat installation, windowed profile creation, registration, 18-tool discovery, two simulated status results and removal. The profile survived uninstall unchanged. Shell integration was suppressed during automated installation. No hardware mutations were performed. Unverified desktop sessions and signing remain open. [License options](docs/LICENSING.md) await the owner.

## 15 · Windows first use and desktop hosts

Started from 7cb3559. Rechecked the downloaded unsigned RC2 setup against its release hash. Installed in a disposable directory with a space, suppressing shell changes, then opened the bundled manager with a blank home and no development tools on PATH. The blank Save action requested a valid name. Both tabs opened. The empty client tab told a beginner to find a file that did not yet exist. Settings paths were clipped at the right. Added first-save guidance, explicit Reload and Register directions and a check after Browse. Existing settings and test permissions stay intact. The independent screen walkthrough was agent-operated. Windows trust, Start menu integration and first-time human usability remain unmeasured.

The first isolated VS Code session exposed zero Klipper tools. The server picker showed the global registration stopped. After Start Server, VS Code 1.139.0 exposed 18 tools through its native editor API. A real invocation returned both synthetic states and reached exactly two loopback endpoints. The new repeatable check reproduced it and after removal found zero relevant tools and zero requests. Cursor 3.21.18 connected after initial authentication errors and wrote 18 schemas including fleet_status. Its extension API exposed zero tools. A fresh repeat also yielded zero requests and correctly returned incomplete. The manager removed the entry. No Copilot chat or Cursor account request was made. Claude Desktop and Windsurf were absent. See [#10](https://github.com/khisanthax/Klipper-MCP/issues/10). These are Windows observations only.

## 16 · Critical review of migration and diagnostics

The manager could show Registered for a staged profile missing the data binding needed by backups. Check the migration marker and surface a dedicated mismatch. A missing environment variable blocked every printer in a long-lived process. Exclude that printer, preserve its error in fleet reads and backups, and reject direct use. A later invalid profile left newly created HTTP clients open. Rejected reloads now close the new clients. Compact negative offsets were misread as UTC and valid JSON scalars in recorder logs interrupted the entire read. Parse the compact offset and report unusable rows. The seven new regressions all failed before correction and passed afterwards. The full intermediate suite passed 161 tests. Only synthetic migration data was used. No changes to a working deployment.

## 17 · Failure and recovery qualification

Two camera challenges failed initially. An unrelated list outage masked a configured source and a successful response with zero bytes passed the image check. Resolve explicit sources first, reject empty content and retain error isolation. In simulation a 502 from the primary left the alternate available. Subsequent primary access worked. A timeout returned a sanitized error. This does not establish image freshness, optical quality or hardware availability.

The first repeated-call exercise lost the primary 503 behind an unsupported fallback GET. A regression with distinct 503 and 502 failures confirmed the error loss. Both errors now survive, stale caches clear and no command is replayed. The initial simulator also closed an unread POST body, causing connection resets on Windows. It now consumes each request and counts the fallback separately.

164 tests passed locally. One continuous Windows source session made 1,000 status calls, 2,000 object queries and 50 fallback reads. The unaffected model reported standby throughout. All 50 injected outages were visible and all 50 next calls recovered. Initialization and listing took 1,367.89 ms, first call 622.37 ms, warm median 11.35 ms and warm p95 14.21 ms. Median compact structured payload was 326 bytes. This is a bounded loopback run. Multi-day stability remains open.

In ten labeled synthetic messages the existing issue expression matched four of five positives and two of five negatives. It missed “controller stopped responding” and matched “no error reported” and “timeout configured to 30”. Retain broad searchable evidence rather than tune to ten strings. Causality and real diagnostic accuracy remain unverified. See [reproduction steps](TEST_PLAN.md#desktop-and-service-qualification).

## 18 · Published preview verification

Built [RC3](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.3) in a clean anonymous clone of [7b346be](https://github.com/khisanthax/Klipper-MCP/commit/7b346be0406b41bbdf17dcbecbacae19ed7e55f5). The [hosted suite](https://github.com/khisanthax/Klipper-MCP/actions/runs/48996248831) passed 164 tests on Windows, 163 with one skip on macOS and 160 with four skips on Ubuntu. Non-Windows runs skipped a Windows OpenSSH check. The Ubuntu runner lacked a display for three Tk tests. All three ran the isolated wheel through uvx. Twine strict validation passed. Reviewed 26 wheel and 33 source archive entries.

The Windows installation passed the first-use checks in isolation, then repeated the 1,000-call exercise with 50 primary 503 and fallback 502 pairs. It observed 50 next-call recoveries. Setup and list took 6,499.59 ms, the first call took 727.08 ms, warm median was 10.38 ms and p95 was 13.68 ms. Median compact structured size was 326 bytes. These timings are local samples. In the RC3 desktop test the picker had closed. Reopening **MCP: List Servers** allowed Start Server. VS Code 1.139.0 returned both simulated states after listing 18 tools. Restart after removal exposed zero matching tools and made zero requests. Cursor's schema check was against RC2. No account-based session was qualified.

Re-downloaded all four assets anonymously. Compared every byte, verified the three SHA-256 entries, the release page, tag and all 81 archived source files. Windows setup SHA-256 was `91ed0b4a4a8573d866917533502c3294d0e9267dcc272d4b5a22fb6e8e9c7b66`. The downloaded setup passed repeat installation, windowed Tk form, first-save guidance, profile retention, selected settings lifecycle, 18-tool discovery, both simulated status results and uninstall. Setup was unattended with shell integration suppressed. No SmartScreen decision, ordinary Start menu entry or human study was tested. No private registration change, hardware interaction, code signing, PyPI upload or license choice. Keep [#6](https://github.com/khisanthax/Klipper-MCP/issues/6) and [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) open.

## 19 · Diagnostic evidence

Starting at [2e4ad1d](https://github.com/khisanthax/Klipper-MCP/commit/2e4ad1d4c6284dbc19d0a257f131e42fa2d410f9), reproduced the RC3 tendency to flag settings and clear counters while missing plain-language failures. Created [three separate sets](TEST_PLAN.md#diagnostic-and-recovery-regression) with equal positive and negative counts for each of Klipper, Moonraker, AFC and Happy Hare. The ten earlier smoke cases remain separate. An actionable fault is positive. A routine, explicitly cleared or operator-requested event is negative. These are synthetic labels, not verified causes or independent field samples.

| Set | Faults detected | Misses | Routine messages flagged | Correct routine results |
| --- | --- | --- | --- | --- |
| Development, RC3 | 14/40 | 26 | 18/40 | 22 |
| Development, revised | 40/40 | 0 | 0/40 | 40 |
| Challenge, RC3 | 8/20 | 12 | 11/20 | 9 |
| Challenge, first attempt | 14/20 | 6 | 2/20 | 18 |
| Challenge, after review | 20/20 | 0 | 1/20 | 19 |
| Later review, RC3 | 6/24 | 18 | 6/24 | 18 |
| Later review, revised | 20/24 | 4 | 1/24 | 23 |

The initial challenge retained ambiguity around movement, tolerances, full storage and interrupted transfers. Extended the related failure classes. The challenge became regression evidence once examined. A benign calibration warning still matched. Avoid blanket suppression of warnings. Froze the rules before the 48-message review and retained its errors. Each family yielded five detections in six positives. Misses involved a homing stall, rejected authentication, an unassigned AFC lane and unexpected gate emptiness on Happy Hare. The one false positive was a manual MMU pause. These are leads to review in context. No claim of universal sensitivity or false-alarm rate follows.

Four initial integration failures included noisy evidence pushing a real fault off the first page, malformed console events, non-fault log matches and the development comparison. Review caught five more failures. Lane and gate zero lost genuine errors, partial service responses discarded other observations, and substrings of communication and download were counted as tool changes. The revised selection handles explicit negatives locally, separates submitted commands, scores before display truncation and leaves raw searches available. All 20 diagnostic regression tests passed. Future evidence should come from independently labeled, privacy-reviewed logs.

## 20 · Repeated failures and recovery

The previous gateway test could pass despite a broken persistent connection, an unusable success response or a dropped write acknowledgement. Nine new tests initially failed. Replacing a profile during a POST closed the pending reply. An empty status could look successful. A matching RPC identifier or an arbitrary result could be mistaken for script success. Retire changed clients after pending HTTP activity drains. Invalidate discovery on unusable status and keep the fallback separate. Validate the [JSON-RPC envelope](https://www.jsonrpc.org/specification) and the [Moonraker script result](https://moonraker.readthedocs.io/en/latest/external_api/printer/). A nonstandard script reply leaves the result uncertain. The original mock echoed a method name, so the success fixture now returns the documented result.

The [socket tests](tests/test_connection_cycles.py) alternated 24 uncertain script replies with 24 fresh successful reads, including missing results, Boolean identifiers, null results and socket closure. Exactly 48 requests arrived. The replacement test observed one submitted POST and one intact reply. These tests establish software behavior only.

A development build ran `python -m scripts.soak --mixed --calls 50000` in 340.20 seconds over 1,502 loopback connections. Both fixtures received 50,000 queries each. The affected fixture received 2,500 fallback reads, 500 per fault class. All 2,500 next calls returned fresh printing status, with standby on the other fixture throughout. Warm median 6.53 ms and p95 8.92 ms. This predates final setup error and progress handling. Repeat separately on the installed candidate. No multi-day, physical or wireless reliability inference.

## 21 · First use and critical review

All 13 new [setup tests](tests/test_setup_recovery.py) initially failed. A user could point a working client at a malformed profile file. Registration and update now validate the file before editing, preserve client bytes on rejection and leave removal available. The manager explains first save, credentials, permissions, service outages, redirects, timeouts and wrong addresses without showing the response body. The 69 focused installer tests passed. See [recovery instructions](docs/QUICKSTART.md#if-test--discover-fails). The Windows check now includes a rejected update. The desktop runner checks each named fixture's job in the actual returned data and records extension presence and cache evidence separately.

Six more failures surfaced on reviewing partial status and profile changes. A display reporting zero could appear 70% complete. A nonnumeric value could discard the job and invalid durations could produce negative estimates. Preserve valid zero, accept a usable secondary reading when needed and omit unjustified estimates. Check for replaced profiles before starting HTTP, WebSocket or SSH work. An unreadable submission reply explicitly warns of uncertainty. The initial retest assumed missing progress was a null field. Corrected the test to accept the established omission of unknown values. No changes to tool schemas, command registries or the private installation.

The 15 connection tests and all 212 local Windows tests passed. Dependency, lint, formatting, a final 100-call simulation with five recoveries and the 18-tool loopback demo passed. Compared the server definitions, command module and both reference catalogs byte-for-byte with Pass 18 after normalizing line endings. Next check the shipped runtime, editor hosts, package and clean GitHub builds.

## 22 · RC4 qualification

Built [v1.0.0-rc.4](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.4) from a clean public checkout of [0c9a204](https://github.com/khisanthax/Klipper-MCP/commit/0c9a204e34c671d05fd15ad34caf9c9146cd1d7a). The [CI jobs](https://github.com/khisanthax/Klipper-MCP/actions/runs/49012251774) passed on Windows (212), macOS (211 with one Windows OpenSSH skip) and Ubuntu (207 with the Windows skip and four display skips). Each ran the diagnostic evaluation, a 100-call mixed simulation, package builds and isolated uvx checks against two synthetic profiles. The local wheel and source archive passed strict metadata checks and review of 26 and 33 members respectively.

### Installed reliability

The unsigned Windows x64 bundle completed 15,000 calls in 131.28 seconds using 452 HTTP connections. Observed 30,000 primary reads and 750 fallback reads. For each of the five faults in the [test plan](TEST_PLAN.md#diagnostic-and-recovery-regression), 150 of 150 subsequent independent status calls recovered. No job was attributed to the unavailable fixture and the other fixture stayed readable. Initialization and listing took 3,988 ms. First call 432 ms, warm median 8.14 ms, warm p95 11.52 ms and median structured result 326 bytes. The machine also ran editor tests. Treat these timings as a single observation. Neither this nor the development run simulates a whole day, host sleep, physical effects or every network failure.

### Native applications

- VS Code 1.139.0 initially showed the server stopped. After Start Server its API exposed all 18 tools. An invocation returned parsed jobs of standby for bench and printing for enclosed, with one matching request each. Removal and restart gave zero matching tools, zero fixture queries and no registration. The isolated session had no Copilot Chat extension.
- Cursor 3.21.18 (editor API 1.128.0) generated 18 named tool schemas, including `fleet_status`. No matching callable tool appeared in the extension API and no fixture was queried. Removal and restart left no registration and no file at the tested status cache path. The qualification command correctly exited unsuccessfully. This does not establish account behavior or complete cache removal.
- Codex CLI 0.177.3, Claude Code 2.1.346, Gemini CLI 0.73.0 and Copilot CLI 1.0.125 each discovered and invoked the status tool through the installed server with both fixture paths, then passed native removal checks. The first Claude launcher returned Windows error 216 before startup. Using the actual Windows x64 binary from the same package fixed the test. Updated [test instructions](TEST_PLAN.md#native-windows-hosts). Codex used app-server and the other three used local provider fixtures.
- Claude Desktop and Windsurf were unavailable. Keep [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) open for approved client environments, Cursor and Copilot Chat. No personal accounts or registrations were used.

### Public download

Downloaded the four release assets anonymously and compared every byte and all three SHA-256 entries. The tagged archive matched all 88 source paths and contents. Windows setup SHA-256 was `04adae71cf6cdda95d2fbae5988f6c65bf6746881964751bc7fadb8d7e7da838`. Both the original and downloaded installers passed two installations, windowed first save, a rejected malformed update preserving client bytes, registration lifecycle, 18-tool discovery, both fixture states and uninstall retaining the saved profile. These checks ran in disposable homes with shell integration suppressed. No novice study, SmartScreen acceptance, ordinary shortcuts, live hardware, private upgrade or multi-day service test. Keep [#6](https://github.com/khisanthax/Klipper-MCP/issues/6) open. Signing, licensing and any public package-index upload remain undecided.

## 23 · RC4 post-installation field audit

The previous [rehearsal](docs/MIGRATION.md) established data parity and rollback. After the owner authorized migration and live reads, verified the installed [RC4 release](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.4) against [0c9a204](https://github.com/khisanthax/Klipper-MCP/commit/0c9a204e34c671d05fd15ad34caf9c9146cd1d7a). Public development baseline [0bb68bd](https://github.com/khisanthax/Klipper-MCP/commit/0bb68bd283711557c8d6dcff1a78720f552d9992). No runtime change in this pass.

### Launch and rollback

The original session still used an older process after the registration changed. Two independent Codex CLI 0.177.3 app-server launches used the saved registration without a temporary profile or server override. Checked the child process executable and script for both launches. Both exposed the same 18 tools, returned five ready controllers via `fleet_status` and listed ten local backup IDs. Confirmed the RC4 manager loaded all five profiles. Old sessions must end before mixing writers. The test of a disposable client initially encountered a Windows file lock during cleanup after invocation and removal succeeded. Allowing time for process shutdown resolved the test.

Compared 22 installed files with the release revision. All original data files and indexed backup entries passed integrity checks. Four previously implicit history routes were preserved explicitly. Unrelated settings and client timeouts matched. A shadow registration rolled back byte for byte. The prior runtime, data and settings backup remain available. Preserve any later edits and follow [switch and rollback](docs/MIGRATION.md#switch-and-rollback) if needed. No live restore was performed.

### Live reads

- No commands, objects or loaded macro definitions were lost. Compared the full per-profile sets and loaded definitions, 25 individual macro inspections and five source lookups. The revised catalog also recognized 28 runtime macro objects without configuration definitions. An instance with no usable registry retained its fallback inventory.
- All five profiles returned status, recent job history, configuration listings, logs, trends, diagnostic evidence, mesh responses, WebSocket queries and subscriptions. All four configured SSH targets and all four configured archive reads matched. The profile without those routes was evaluated through Moonraker. Fourteen tools were used with read-only operations. The full 18-tool listing does not imply physical acceptance.
- Both observed MMU families retained their controller classification and lane or gate evidence. All four configured inventory connections were connected with consistent active IDs or nulls and no pending reports. A separate client replay counted two auxiliary motors as additional spool positions. The same object layout was present before and after the switch. The MCP view matched the declared lanes. Keep assignment and physical verification separate.
- An unrelated archived service group already showed restart failures before the migration. No service was changed. No print, G-code, restore, inventory update or camera capture was attempted. Companion service checks cannot establish every phone, cloud or physical workflow.

### Matched timing sample

The [timing procedure](TEST_PLAN.md#authorized-post-installation-comparison) used two independent MCP commands and a real five-profile fleet. Each runtime returned all five controllers on five first calls and 20 alternating warm calls. Measures are milliseconds. The cold total is the median of individual totals.

| Metric | Predecessor | Installed RC4 |
| --- | ---: | ---: |
| Initialization through tool list, median | 1,171.50 | 1,365.13 |
| First status after initialization, median | 1,546.12 | 367.87 |
| Cold start through first result, median | 2,668.71 | 1,721.55 |
| Warm status, median | 257.05 | 255.43 |
| Warm status, inclusive p95 | 508.68 | 274.53 |

Initialization took longer on this host. Median time to the first result fell about 35%. Typical warm latency was similar. These small samples cannot predict future tail latency or long-term uptime. No migration-related regression required a runtime correction. Local software regression checks passed with 212 tests, dependency checks, lint, format and the separate two-fixture demo. Remaining scope includes independent field diagnostic labels, desktop account checks and separately authorized hardware qualification.

## 24 · Operational adoption

Compared [the prior audit](#23--rc4-post-installation-field-audit) with two more independent Codex app-server starts. Each used saved settings, spawned the installed RC4 interpreter and script, listed 18 tools, reached five real controllers and found the expected backup listings. An older host still held predecessor processes. A fresh app-server test cannot certify every open chat. Retire earlier hosts before writes. Local guidance now favors the registered MCP and compact, targeted reads.

The installed run completed 109 read calls across 15 tools. It included eight named image decodes, the configured SSH and archive routes, both MMU types and loaded versus on-disk macro inspection. Three other interfaces ran through [loopback only](TEST_PLAN.md#operational-regression). The initial measurement probe expected structured data from a bare dictionary return. A typed counter and parsing check corrected the probe. All timing and request counts exclude that private probe call.

The assumption that a job visible in native history would also appear near its end was wrong. In four cases with known end times, installed RC4 returned one cancellation but omitted all three shutdowns from both diagnosis and trends. Another interrupted job had no recorded end. Two new fixture checks failed before the change. Applying the lower bound locally to one server page fixed the omission without adding a lookup. A separate installed check recovered all four by widening the start as described in the [operator reference](docs/OPERATIONS.md#short-incident-windows). The four bounded windows yielded no timestamped fault leads. Job identity and status cannot establish cause.

## 25 · Critical review

Instrumentation showed two object-list reads per fresh overview and first tool-change diagnosis. Initial concurrency and malformed-page tests both failed. A separate listing lock and shared cache reduced those calls from 11 to 10 and 14 to 13 HTTP requests respectively on the two measured targets. Fresh catalog reads still respect refresh. The first validation change rejected good macro names in a partially malformed page. A failed preservation test drove a correction to keep valid names with explicit coverage and avoid caching partial results.

A sampled timestamped lead lost its trigger after truncation. The latest three Klipper log lines on four controllers had no interpreted time. A fixture also showed one malformed camera entry could break the entire overview. Both new tests failed initially. Compact excerpts now retain the matching region, time-bounded logs report untimed exclusions and discovery isolates damaged optional data. The scanner rules were not tuned to the review set. Keep all previously reported false positives and misses in scope for independent evaluation.

The interim suite passed 217 tests. The expanded Windows run passed 219 with lint, formatting, dependency checks, two-printer demo, 18 unchanged signatures and both reference catalogs identical to RC4. A source recheck passed 101 comparable reads without repeating the eight image requests. The source and installed runtime each recovered on the next call after 50 injected faults across 1,000 loopback calls. No live actions. Next verify the published revision independently, including packaging, recovery and the [remaining release checks](KNOWN_ISSUES.md).

## 26 · Independent operational qualification

Checked the original read-only acceptance criteria against [5fa1e60](https://github.com/khisanthax/Klipper-MCP/commit/5fa1e60fbc77c330f7bf8fe20c70e70eabfe8ef6) from a fresh, unauthenticated public clone. This is a separate verification pass by the implementer. It provides no third-party field labels. Reviewed the time predicates, refresh and cache lock ordering, partial failure paths and simulation boundaries. Reconciled native launches, tools, configured routes, backups, per-profile results, incident matches and the release comparison against private records. See [all 18 interfaces](docs/OPERATIONAL_QUALIFICATION.md), including the installed workaround and the separation of real and simulated calls.

A development-environment slowdown could have been mistaken for a code regression. Alternating the source and installed versions with the same interpreter produced first-diagnosis medians within two milliseconds after rounding. The final measurement retained a trigger in all 18 sampled timed previews. It did not demonstrate a general improvement in latency, payload size or causal accuracy. Use the smaller state tool for state-only questions. No further source regression emerged.

| Environment | Passed | Skipped | Additional results |
| --- | ---: | ---: | --- |
| Windows public clone | 219 | 0 | Dependency, lint, format, demo, history scan, diagnostic report, wheel, source archive and isolated uvx passed |
| [Windows CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49032809334/job/150820565647) | 219 | 0 | All steps passed |
| [Ubuntu CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49032809334/job/150820565957) | 214 | 5 | Four display checks and Windows-only SSH skipped |
| [macOS CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49032809334/job/150820565953) | 218 | 1 | Windows-only SSH skipped |

[All jobs](https://github.com/khisanthax/Klipper-MCP/actions/runs/49032809334) passed with packaging, the two-fixture demo, the diagnostic report and 100 mixed loopback calls each. Test builds stayed local or in CI. The installed preview and its release assets were preserved. No public package publication. Desktop account tests, separate hardware consent, Windows distribution decisions and long-running field checks remain [open](docs/OPERATIONAL_QUALIFICATION.md#recovery-and-remaining-gates).

## 27 · RC5 packaging

Started at [7c43883](https://github.com/khisanthax/Klipper-MCP/commit/7c4388315a508ed749c0b3fbd26a1ea179b6c338). The previous assumption that overwriting program files was sufficient failed a wheel overlay check. Python found both RC4 and RC5 metadata. Setup now removes only the five RC4 distribution metadata files and their directory if empty. The compiler uses the project version, and the builder selects the matching wheel. Added an [isolated upgrade and rollback test](scripts/upgrade_check.py) with a pinned previous installer and suppressed application restarts.

All 219 existing Windows tests passed. Dependencies, lint, format and two-fixture demo passed. The unchanged 48-message review retained four misses and one false alarm. No runtime source changes or new printer operations. Verify the actual installer, clean build, downgrade procedure and release downloads separately. No claim about human acceptance, signatures or field reliability.

## 28 · Regression and RC4 migration readiness

The [RC5 build revision](https://github.com/khisanthax/Klipper-MCP/commit/e0872d8dc0a22f09335fb7350824e43e6dd2b0c3) came from a clean, unauthenticated public clone. All pre-existing tests, server and fleet source, Python manager modules and both catalogs matched Pass 26. No test was removed or weakened. [CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49035841470) ran the demo, diagnostic report, recovery exercise, history check, build and isolated wheel test on every platform.

| Platform | Passed | Skipped | Evidence |
| --- | ---: | ---: | --- |
| Windows x64 local and clean clone | 219 each | 0 | Dependency, format, lint, two-printer demo and unchanged synthetic diagnostic scores |
| [Windows CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49035841470/job/150830363264) | 219 | 0 | All steps passed |
| [Ubuntu CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49035841470/job/150830363238) | 214 | 5 | Four display checks and Windows-only SSH excluded |
| [macOS CI](https://github.com/khisanthax/Klipper-MCP/actions/runs/49035841470/job/150830363054) | 218 | 1 | Windows-only SSH excluded |

**Windows lifecycle.** Clean install, repeat, both manager tabs, first profile save, invalid update rejection, selected client changes, uninstallation and profile retention passed. The previous upgrade assumption was tested by [rehearsing](scripts/upgrade_check.py) RC4 → RC5 → uninstall → RC4 in the same program location. Each stage reported just the expected version, listed 18 tools and read both simulated printers. Client settings, unrelated content, profile and sample backup index stayed byte-identical. Use the [tested rollback sequence](docs/MIGRATION.md#rc4-to-rc5). The tests suppress shell integration. They do not measure an interactive trust prompt, Start menu behavior or a first-time user's experience.

**Runtime.** All 26 wheel members matched the installed payload. An isolated native Codex app-server discovered and called the installed candidate on both fixtures and passed removal. The real stdio interfaces for `gcode`, `control` and `backup_config` passed with temporary loopback data only. Mixed loopback testing saw 25 faults in 500 calls with 25 next-call recoveries. These samples cannot establish continuous uptime.

**Field reads.** A separate RC5 installation using the existing profile and data paths returned all five controllers without query errors. Its 18 tool names matched the prior list. Fifteen interfaces exercised real read paths, including macro and object inspection, controller discovery, four configured SSH and archive routes, ten backup IDs and a decoded camera sample. The saved client configuration and 187-file data manifest were unchanged. All 158 indexed blob references verified.

For the [previous incident sample](docs/OPERATIONAL_QUALIFICATION.md#incident-reconstruction), the packaged server found all three previously missed shutdown IDs in `diagnose` and in the failure examples from `trends` using the original 180 seconds before and 61 seconds after each end. A cancellation remained outside failure examples. One interrupted job without a recorded end was verified only in history. No root cause or population detection rate follows from this result. No switch or printer change. Next verify public downloads against the tested bytes.

## 29 · Independent release qualification

The [published RC5 preview](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.5) targets [e0872d8](https://github.com/khisanthax/Klipper-MCP/commit/e0872d8dc0a22f09335fb7350824e43e6dd2b0c3). This was a separate download and installation pass by the implementer. No independent human study was performed.

The first download check stopped before transfer because the test destination lacked a parent folder. Creating the full temporary directory fixed the harness. Downloaded all four assets without authentication. All bytes matched the local release build, the [checksum manifest](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/SHA256SUMS.txt) matched the three packages, and all 92 tagged archive paths and contents matched Git archive. Installer SHA-256 is `a96460005f26d3a086d98e24b82d1cfc04b23e17d73870e4a88adf7731459d87`.

Inspected 26 wheel entries and 33 source package files, including generated setup metadata. Both packages passed strict Twine checks. Building a new wheel from the source archive reproduced all 25 non-RECORD entries. The downloaded wheel launched the manager and returned both fixture states through uvx. The downloaded setup passed clean install, repeat, graphical form checks, client settings checks, uninstall, in-place RC4 upgrade and rollback by reinstalling RC4 after uninstall. The matching prepublication package supplied the field evidence in [Pass 28](#28--regression-and-rc4-migration-readiness). No repeat field access was needed.

The existing deployment stays on RC4 pending owner authorization. Licensing, signing, broader desktop evidence, physical acceptance and sustained field observation remain open under [release readiness](https://github.com/khisanthax/Klipper-MCP/issues/6). No PyPI upload.

## 30 · Authorized RC5 deployment

Starting from 05564ff and the [Pass 29 download](#29--independent-release-qualification), verified the installer checksum and saved settings, instructions, both installers and the complete external data tree. Rehearsed the registration change and reversal on a copy. The original host was still running RC4, so this deployment used a separate program directory to avoid overwriting loaded files. Windows setup registered RC5, including its manager shortcut and uninstall entry. Retained the old files for recovery. Only the selected MCP command and script path changed in server settings. Updated local operator guidance. No data relocation or printer edits.

Verified the installed wheel contents before relying on the switch. The original data directory name still reflects the earlier version. It does not identify the running code. Existing client processes can retain RC4 until fully closed. See [recovery for separate directories](docs/MIGRATION.md#separate-program-directories). The active system was never downgraded.

## 31 · Fleet regression and performance

Compared the installed launch command with the RC4 baseline. All 18 names and input schemas matched. Fifteen tools ran against real equipment. Five controllers responded without query errors. Discovery retained 1,326 command and 492 macro entries across profiles. Checked loaded macro definitions, WebSocket and server responses, AFC and Happy Hare topology, four connected Spoolman links, four SSH and four archive reads, ten backup IDs, configuration includes and file reads, logs, meshes and one decoded camera frame. Shared settings and data remained intact. Companion application workflows and physical actions were outside this read-only test.

For each of three known shutdowns, both `diagnose` and `trends` returned the correct job ID and status in the original interval from 180 seconds before to 61 seconds after the end. A cancellation stayed out of failure examples. Checked an interruption without an end in history only. This confirms recovery of these records, without establishing general diagnostic accuracy.

All 219 Windows tests, lint, formatting, dependency checks and the 18-tool demo passed. Tested `gcode`, `control` and `backup_config` only with fixtures. The installed bundle completed 500 simulated mixed calls and recovered on the next call in 25 of 25 injected cases. The frozen diagnostic sample retained 20 true positives, 23 true negatives, four misses and one false alarm. No classification changes.

| Median elapsed time in ms | Samples per build | RC4 | RC5 |
| --- | ---: | ---: | ---: |
| Start through first fleet response | 4 | 1,756 | 1,939 |
| Warm fleet response | 6 | 186 | 173 |
| Separate startup through tool listing | 6 | 1,306 | 1,338 |

The first fleet response took about 183 ms longer at the median. Ranges overlapped (1,626–1,969 vs 1,800–2,027 ms). A separate comparison without printer calls showed a smaller startup difference. These short local runs cannot isolate a release effect. Monitor cold starts during ordinary use.

## 32 · Independent launch and recovery review

Rechecked through two new native Codex app-server processes using saved settings without a launch override. The first harness attempt verified the process and fleet response, then a variable collision broke the probe. Corrected the probe and repeated both sessions successfully. Each launched the installed RC5 interpreter and script, listed 18 tools and returned all five controllers. Additional calls checked incident recovery and backup listings. This verifies new processes. It cannot refresh an already open desktop session.

Separately confirmed installed distribution version `1.0.0rc5`, all 26 wheel entries, 19 Python modules against tag e0872d8 after newline normalization, both recovery installer hashes and equality of 187 data files including verification of 158 indexed blob references. Other MCP settings matched. A separate project trust entry was left intact. No migration defect identified. This is a separate review by the implementer. The [rollback rehearsal](#29--independent-release-qualification) remains isolated. Long-term behavior, physical acceptance and other client qualifications remain open.

## 33 · Operational baseline

The prior instructions named RC5 but lacked a durable reporting workflow. Preserved the existing guidance and added the standing version, MCP precedence over manual routes and [reporting requirements](AGENTS.md#operational-findings). Verified the saved file and launched an ephemeral read-only Codex CLI 0.177.3 session outside the repository. Without supplying the answers, asked for a fleet overview plan, known macro lookup, fallback rules and handling of an observed inefficiency.

The session selected registered RC5, one compact fleet status request, direct command inspection and routed fallback. It identified both reporting destinations, duplicate checks, cross-links, privacy and the limit on changes. Rechecked the saved instructions, server script, interpreter and profile fingerprints. No live calls or installation changes. This checks instruction inheritance and reasoning only. [Pass 32](#32--independent-launch-and-recovery-review) covers actual invocation.

Corrected a stale installer link and separated historical guidance from current practice. [Issue 14](https://github.com/khisanthax/Klipper-MCP/issues/14) tracks the existing history limit. No new field failure inferred.

## 34 · Native MMS discovery

From 50e57e0, reviewed [#15](https://github.com/khisanthax/Klipper-MCP/issues/15). RC5 recognizes AFC ViViD but a native mms object with numbered slots falls through to an unknown controller. Raw inspection required separate queries. A read-only object survey confirmed native status, swap, recovery and environmental fields. One unrelated endpoint timed out, so its software is unqualified. Implemented projection and detail discovery. Four initial fixture tests passed. No motion or command invocation on equipment.

## 35 · Command and diagnostic review

Separated internal helpers from public names, expanded functional groups, retained zero and unknown readings and restricted compact mapping keys. Commands use refreshed inventory and a single dispatch. Added tests for partial status, unknown outcomes and firmware-dependent names. Regrouping load commands left one stale test expecting the old miscellaneous category. Six passed and one failed. Updated the expectation to the feed path group. All seven passed with the full suite. The diagnostic topic retrieves matching evidence. Existing severity rules still miss some faults and can flag routine activity.

## 36 · MMS qualification

Replayed object field names with placeholder values and classified 114 observed command names including four internal helpers. A separate loopback MCP client invoked filament detail, correlated a simulated failure through diagnose and verified refusal of an absent control action. Windows passed 226 tests including the prior 219. Demo listed 18 tools. The mixed 100-call simulation recovered after all five injected faults. Dependency, lint and format checks passed. The frozen four-family evaluation remains at four misses and one false alarm. It supplies no MMS accuracy estimate. Physical verification, packaging and switching the active runtime remain separate.

## 37 · RC6 packaging

Started at 4f67a7c. Updated the project version, kept all server modules byte equivalent after line ending normalization and added explicit cleanup of the five prior RC5 metadata files. Retained the RC4 cleanup. The upgrade rehearsal now pins the published RC5 digest. A preliminary edit expected a different test-plan phrase and stopped before building. Corrected the documentation match and checked the resulting diff. Built wheel, source archive and unsigned Windows x64 setup from a tracked index export using locked runtime wheels. Both distributions passed strict Twine validation. [Release notes](CHANGELOG.md) and [rollback](docs/MIGRATION.md#rc5-to-rc6) cover the switch.

## 38 · RC6 independent Windows checks

Clean installation, repeat setup, Tk manager, registration, removal and uninstall passed on disposable paths. In-place RC5 to RC6, followed by removal and RC5 reinstall, preserved the client, fixture profiles and backup index. Each step returned one version, 18 interfaces and two fixture states. First wheel probe lacked uvx on PATH. Restoring the project environment to PATH passed isolated wheel launch, manager and both reads. Windows passed 226 tests, dependency, lint and format checks, demo and recovery after five mixed simulation faults in 100 calls. The existing diagnostic challenge still includes four misses and one false alarm on the frozen review split. An extra archive search flagged profile filename references and API documentation. Manual inspection found ordinary code and reference text. No personal profile packaged.

## 39 · RC6 read-only staging

Verified a separate extracted runtime against all wheel entries and original source modules, plus a single installed version. Initial probe had a local argument collision at command inspection. Corrected the probe. Compared slot fields, sensor evidence, mapping, recovery, buffer, cutter, dryer and purge data against the raw status in the same response. Command inventory agreed with filtered discovery. Macro inspection and diagnostic source collection passed. No filament operations. [Issue #15](https://github.com/khisanthax/Klipper-MCP/issues/15) covers native reporting. A pre-existing controller timeout persisted on the candidate and an independent HTTP transport check. Four controllers ready, five profiles accounted for. Keep fleet acceptance partial pending the offline endpoint. No fault inferred from a current sensor value.

## 40 · RC6 deployment

[Release 996ca0a](https://github.com/khisanthax/Klipper-MCP/commit/996ca0a77b798ae96fa0d92479a29f1aca68035c) passed [all three jobs](https://github.com/khisanthax/Klipper-MCP/actions/runs/52029964649). The tracked build inputs matched after newline normalization except for subsequent review and log entries. The initial byte comparison stopped on script line endings. Verified all four anonymous [release downloads](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.6) against GitHub digests and the tested files. The unsigned setup SHA-256 is `7ef44fc231d658bb39dd380cd633fe63c63645dde3c7979177870f468091255f`.

Saved and verified the existing data tree, profiles, instructions, settings and recovery packages. The settings editor rejected reversal toward an absent program folder. Tested both directions with an extracted runtime and again with the installed target. A local tag lookup returned no local names. Checked the remote revision directly. Installed in a separate program directory. Only the interpreter and script changed in client settings. Verified package metadata, installed files, Windows registration, the retained RC5 program tree and identical shared data including backup indexes. Confirmed the reverse settings edit on a duplicate and saved [rollback instructions](docs/MIGRATION.md#rc5-to-rc6).

A quoting error stopped the first native process probe before launch. Corrected the probe and verified that a fresh Codex app-server launched the RC6 interpreter and script from saved settings. All 18 signatures match RC5. Native invocation confirmed slot data and grouped commands. The pre-existing unreachable endpoint remained unavailable across the switch. Other profile reads passed. Full fleet acceptance requires that endpoint to return. Existing desktop processes need a full exit and relaunch before writes. This release leaves [physical acceptance](https://github.com/khisanthax/Klipper-MCP/issues/3) open.
