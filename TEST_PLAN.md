# Test plan

## Reproducible public checks

From a clean checkout follow [setup](README.md#try-two-simulated-printers), activate the virtual environment, then run the following. The test fixtures and demo use synthetic data. No printer credentials are required.

```sh
python -m pip check
ruff check .
ruff format --check .
python -m pytest -q
python -m scripts.demo
python -m scripts.review --history
```

[GitHub Actions](.github/workflows/test.yml) runs the simulation, static checks, dependency validation and history review on Windows, macOS and Ubuntu with Python 3.13. The public import added five tests, followed by two repository regressions for a baseline of 86. Client registration and launch checks extend this suite. The Windows OpenSSH environment regression is skipped on other platforms. The workflow uses a read-only repository token and does not contact a printer or run live qualification.

| Test source | Acceptance criteria |
| --- | --- |
| [Core](tests/test_fleet.py) | Registry fallback, macro cycles and inferred parameters, state, endpoint dispatch, uploads, config hash verification, restore, filters, WebSocket observation and reload behave as asserted. |
| [Review](tests/test_review.py) | Unknown outcomes produce no replay. Concurrent edits are detected. Camera requests exclude Moonraker credentials. Control shortcuts, queue arrays and trend evidence match synthetic expectations. |
| [Qualification](tests/test_qualification.py) | Offline Klippy leaves disk inspection available. Failed captures remain incomplete. Installer timeout edits preserve unrelated configuration. Check schemas, optional journal routing and platform-specific SSH behavior. |
| [Public setup](tests/test_public.py) | A real MCP subprocess sees only two temporary fixtures even with a broken ambient profile path. Verify history routing, child authentication environment, safe examples and catalog fields. |
| [Publication check](scripts/review.py) | Inspect staged artifacts, candidate secrets, path patterns, required README links and optional complete Git history. Manual privacy and provenance review remain mandatory. |

## Optional local qualification

These operations access a locally configured deployment. Run them only in the intended environment. Their resulting files, screen output and environment values can be private. The public demo and CI do not use these commands.

- `python scripts/codex_smoke.py` opens a fresh Codex app-server thread and calls fleet status. Optional `--ssh-profile NAME` exercises a read-only hostname request.
- `python -m scripts.qualify` launches a real SDK client and server. It records read outcomes in local/qualification.json. The reference checklist includes PAUSE, camera, log, mesh and printer.cfg checks. Treat failure of a missing optional feature as a compatibility finding and review the affected evidence.
- `python -m scripts.installed` optionally reads handler syntax via existing SSH routes with remote Python 3 and nice. `python -m scripts.inventory` queries object fields and config includes. Results belong in local/ and remain excluded from Git.
- `python scripts/reference.py` regenerates the public identifier catalogs. Set KLIPPER_RESEARCH to a directory containing klipper and moonraker source checkouts at the [reviewed revisions](THIRD_PARTY.md). Review the resulting identifiers and diff before publication.
- `python -m scripts.benchmark BASELINE PROFILE` requires a trusted read-only compatible Python baseline supporting status and diagnose. This historical comparison is optional. It runs the specified file locally and may fetch a tokenizer encoding on first use. Keep new results in ignored storage.

## Release gate

Repeat relevant tests before and after each change. Record expected skips, failures and corrections. Check the release from a fresh client and anonymous checkout. A preview requires a working demo and published evidence of software checks. A stable decision also requires review of [open acceptance gaps](KNOWN_ISSUES.md). Never substitute control dispatch, a successful HTTP result, a snapshot or current telemetry for an observed physical outcome.

## Client compatibility

Run `python -m pytest tests/test_clients.py -q`. For each target, create disposable settings, register and repeat, change the profile path, remove the integration and compare unrelated settings and backups. Simulate an external edit and invalid settings. The Tk control test skips when Tk or a display is unavailable. Each generated command, argument list and environment must complete SDK initialization, list 18 tools and invoke `fleet_status` on the loopback demo. Client-specific metadata is validated separately.

For native evidence, use an isolated home and synthetic profile path. Record client and version, server registration, trust or sign-in barriers, actual tool-list response and the status result separately. Use `python scripts/codex_smoke.py` with the temporary Codex home. Check `claude mcp list`, `gemini mcp list` and `copilot mcp get klipper_fleet`. The latter only reads configuration. For Inspector CLI use `--config FILE --server klipper_fleet --method tools/list` and then `--method tools/call --tool-name fleet_status` with the same file and server. Review schema warnings separately. Prove that only selected registrations disappear. Never publish client configuration, absolute paths, credentials or native logs.

Test custom path reuse, non-destructive failures and the schema for arbitrary JSON values. Run Inspector with `--strict` on discovery. Retain support for nested arrays and objects, scalars and null. A clean schema report covers the declarations only.

Test both the only-entry and neighboring-server cases. In TOML, retain explicit, inline and unrelated settings when the last server is removed. An implicit parent can disappear. For the release audit, use a credential-free checkout with a space in its path, an isolated user home, the locked installer, independent changes to two clients and native CLI listing after removal.

Run tests/test_variants.py for simulated firmware differences, source conflicts, dynamic macros, unknown dispatch, two-process contention, killed writers and stale hashes.

Build with python -m build. Run python -m scripts.package_check with uvx on PATH. Windows builders can run python -m scripts.windows and python -m scripts.windows_check. The latter uses temporary isolated settings and suppresses shell integration.

Use one Tk interpreter with separate top-level windows for the two editor tests. On a Windows desktop, verify both tabs with synthetic data and capture only those windows. Check the real Test & discover result on a loopback target. Review the pixels and pin the file hashes before adding screenshots.

### Native Windows hosts

Run `python -m scripts.native codex`. Repeat for `claude-code`, `gemini` and `copilot`. Use `--bundle` with an installed Windows directory to test embedded Python. For native CLI binaries use `--executable` with the absolute client path. When testing Claude Code from an isolated package cache on Windows x64, use the platform-specific Windows executable. An uninitialized package launcher can fail with Windows error 216 before starting the client. Gemini expects its JavaScript entry point and Node on PATH. Each client uses an isolated home. Codex uses its app-server. The other three receive a deterministic function request from a local provider fixture. Require two printer requests, both paths and both job states. Verify removal independently. Review provider settings before trying a different client version.

Run `python -m pytest tests/test_shared_processes.py tests/test_legacy.py -q`. Hold an upload, try a competing writer and concurrent reader, finish the upload and verify a stale edit is rejected. Check indexed blobs, original bytes, archive routes and unrecognized options. Follow [the deployment checks](docs/MIGRATION.md).

## Public release checks

Build from a clean clone. Use `python -m twine check --strict` on the wheel and source package. Inspect all members for private files. Setuptools generates an egg-info setup.cfg in the source archive. Inspect its contents separately from the forbidden printer configuration files. Compare the tagged GitHub source ZIP against `git archive` so the project's PowerShell line-ending attributes are applied. Verify the entire path set and each file. Download each release asset anonymously, compare it to the local build and verify SHA-256. Run `python -m scripts.windows_check` with the downloaded setup in dist. The windowed launcher must open both tabs, save a profile in a disposable user home and retain that exact profile through a second install and removal. Do not change active client settings.

## Desktop and service qualification

On Windows run `python -m scripts.desktop vscode "PATH_TO_CODE_EXE" "PATH_TO_INSTALLED_BUNDLE"` from a development checkout with dependencies. Pass the actual Code.exe and the folder containing the installed server. Use trusted binaries. The test creates a disposable profile, extension host, settings, loopback models and separate extension directory. Choose **klipper_fleet** and **Start Server** in the test window. If the picker loses focus or closes, use Ctrl+Shift+P and **MCP: List Servers** in that window. Allow it to close and reopen by itself. Expect 18 matching tools, a parsed response with bench in standby and enclosed printing, exactly one query per fixture, then zero matching tools and requests. Record the presence of the Copilot Chat extension separately. This uses [the editor extension API](https://code.visualstudio.com/api/references/vscode-api#lm). It cannot establish chat success.

Repeat with `cursor` and Cursor.exe. Wait for automatic discovery. Do not sign in. Matching schema files in the new home prove enumeration only. After removal and restart inspect the recorded presence of the specific status schema separately from the registration. Its absence cannot certify all caches were cleared. Incomplete qualification exits unsuccessfully even when registration or the schema count succeeds. No changes to the operator's integrations are required. In a future authorized account session record the same discovery, invocation and removal checks, preserving the difference between an account block and an MCP failure.

Use `python -m scripts.soak --calls 1000` for a repeatable stdio exercise. Optionally add `--bundle "INSTALLATION_FOLDER"` to test installed Windows server code. The ten labeled keyword examples run against the source checkout. Compare initialization, first and warm calls, compact structured bytes, per-path counts, primary and fallback errors, and next-call recovery. The test does not measure days of uptime or physical performance.

## Diagnostic and recovery regression

Run `python -m scripts.diagnostic_check` from the source tree. Cases are authored synthetic messages. The evaluator compares the frozen RC3 keyword expression with the public diagnostic function's timestamped leads. Each case gets a fresh simulated console with one timestamped response. No profile, credential or model is needed. Multi-source and noise tests are separate.

- [Development messages](tests/diagnostic_development.txt) exercise symptom classes, explicit negatives, counts and setup messages.
- [Challenge messages](tests/diagnostic_challenge.txt) were set aside for the first evaluation, then inspected during the second pass. Their final scores are regression evidence.
- [Review messages](tests/diagnostic_review.txt) were added after freezing the revised rules. No rule was changed in response to this set. These messages came from the same author, so they cannot establish field accuracy.
- [Integration tests](tests/test_diagnostic_cases.py) cover command echoes, compact and detailed reports, recorded events, overlapping sources, mixed messages, malformed input and exclusive end times.

Run `python -m scripts.soak --mixed --calls 100` for a short cycle. For the sustained run use `--calls 50000`. Add `--bundle "INSTALLATION_FOLDER"` to exercise a Windows bundle. Each block of 20 calls ends with a fault and a new request that must recover. Rotate gateway errors, connection closure, invalid JSON and two unusable status shapes. Count incoming queries, fallback reads, connections and recovered calls. Keep the original single-outage mode for comparisons. The keyword sample is evaluated in the checkout even in bundle mode. Timing includes loopback overhead. Do not interpret call volume as days of uptime.

Use `python -m pytest -q tests/test_connection_cycles.py tests/test_setup_recovery.py` for repeated WebSocket loss, malformed acknowledgements, replacement of a profile during a pending reply, connection guidance and client-file preservation. All writes are simulated or restricted to disposable local files. The CI workflow repeats the diagnostic report and short mixed cycle on each platform.

## Authorized post-installation comparison

Follow the [migration checks](docs/MIGRATION.md#verify-the-client-after-switching). Keep deployment data outside the repository. Use independent processes with the two registered commands, identical tool inputs and the same network. Measure initialization through tool listing separately from the first full fleet call. Record total time per cold session before taking its median. Alternate the order of warm calls between the two persistent processes, pace requests and check every controller response. Record the sample size and inclusive p95. Keep the hardware read qualification separate from synthetic tests and physically observed operations. No test requires running a macro or changing a printer profile on the host.

## Operational regression

Run `python -m pytest -q tests/test_operational.py`. These fixtures emulate asymmetric history bounds, missing end times, malformed timestamps, concurrent listing requests, refresh, invalid entries, recovery, late matches and degraded optional sources.

Use `python -m scripts.operation_check` or add `--bundle "INSTALLATION_FOLDER"` on Windows. This launches an actual stdio session with a new loopback-only profile and temporary data directory. It verifies exactly one simulated script and pause and checks the temporary backup's index and bytes. It has no switch for real printer profiles.

For an authorized field audit use the [read workflows](docs/OPERATIONS.md#read-workflows). Match job ID and status in short windows against native history, keep leads separate from confirmed causes and check optional source errors. Compare the same input and interpreter when measuring code changes. Exclude private measurement calls from workflow counts. Retain only aggregate results publicly.

## Windows upgrade rehearsal

Build in a fresh clone with one installer in `dist`. Run `python -m scripts.windows_check` for clean setup. Then run `python -m scripts.upgrade_check "PATH_TO_RC4_SETUP"`. The test pins the RC4 setup checksum, registers a temporary client, upgrades in place, uninstalls the candidate and reinstalls RC4. At each stage require one matching package version, the saved command, intact profile, backup index and unrelated settings, 18 tools and both simulated printer states. These unattended checks use isolated paths and omit Start menu and uninstall registry changes.

## MMS regression

Run `python -m pytest tests/test_mms.py -q`. Exercise nested and separate slots, unknown telemetry, optional catalog loss, simulated action validation, uncertain replies, grouped command names and log correlation. Check [field acceptance](https://github.com/khisanthax/Klipper-MCP/issues/3) separately.
