# Development logbook

Newest entries come first. Times are Eastern with UTC offsets. Historical entries preserve the original results using sanitized descriptions and recorded commit times. The earlier identifiers describe the predecessor work only. The public source starts with a separate initial commit. For an entry in its own commit, use [file history](https://github.com/khisanthax/Klipper-MCP/commits/main/LOGBOOK.md) to find the recording revision.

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
