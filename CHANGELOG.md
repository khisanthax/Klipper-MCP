# Changelog

## 1.0.0-rc.6 · BTT MMS and ViViD preview · 2026-12-26

- Recognize native MMS slots, sensor readings, swap mapping, recovery, cutter, buffer, drive and dryer evidence. Use [filament and diagnose](docs/OPERATIONS.md#btt-mms-and-vivid) for read-only inspection.
- Group advertised commands and check availability before control dispatch. Retain all 18 tools. Commands may move hardware, heat or change tags. Physical acceptance remains open.
- Retain external profiles. Windows setup removes known RC5 distribution metadata during upgrades. See [migration and rollback](docs/MIGRATION.md#rc5-to-rc6). Unsigned preview.

## 1.0.0-rc.5 · Incident reporting and discovery preview · 2026-12-12

[Downloads and checksums](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.5) · [Upgrade and rollback](docs/MIGRATION.md#rc4-to-rc5)

- Keep prints ending inside a short diagnostic or trend window, even if they began earlier. Preserve native `history` pagination and filters.
- Show the matching text in long diagnostic leads and count untimed rows excluded by time filters.
- Share a validated object listing between command and device discovery. Preserve usable data and identify malformed optional services. Existing RC4 downloads remain unchanged.
- Derive the Windows version from the Python project version. Retire only the five previous RC4 distribution metadata files during upgrades. Keep profiles and client settings in place.

## 1.0.0-rc.4 · Diagnostics and reliability preview · 2026-12-12

[Downloads and checksums](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.4) · [Software checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/49012251774) · [Qualification](REVIEW_REPORT.md#22--rc4-qualification)

- Improved diagnostics for Klipper, Moonraker, AFC and Happy Hare. [Synthetic results](REVIEW_REPORT.md#19--diagnostic-evidence) include unresolved misses and false alarms. Keep using source logs to investigate.
- Preserve submitted HTTP requests during profile replacement. Handle empty status, zero progress, invalid durations and ambiguous script replies. All 18 tools and command catalogs remain available.
- Show specific setup guidance for common connection failures. Reject invalid profile files before updating registrations. Uninstall retains the user's saved profiles.
- Windows, macOS and Ubuntu checks passed. Windows desktop and CLI results are listed by application in the [matrix](CAPABILITY_MATRIX.md#ai-client-compatibility). Signed-in chat, hardware and multi-day qualification remain open. This preview is unsigned.

## 1.0.0-rc.3 · Desktop and reliability preview · 2026-12-12

[Downloads and checksums](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.3) · [Software checks](https://github.com/khisanthax/Klipper-MCP/actions/runs/48996248831)

Added clearer first-save guidance and detection of mismatched migration data folders. Isolated missing credentials to the affected printer, closed partial reloads and preserved both errors on a failed status fallback. Corrected compact time offsets and malformed recorder rows. Locally configured snapshot sources now work through a camera registry outage and empty responses fail explicitly.

The native VS Code test and the repeatable loopback exercise are documented in the [test plan](TEST_PLAN.md#desktop-and-service-qualification). Account-based desktop invocations, physical acceptance, code signing and licensing remain open.

## 1.0.0-rc.2 · Compatibility preview · 2026-12-12

[Release assets](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.2) · [Windows installer](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.2/Klipper-MCP-1.0.0rc2-Windows-x64.exe) · [Wheel](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.2/klipper_fleet_mcp-1.0.0rc2-py3-none-any.whl) · [Checksums](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.2/SHA256SUMS.txt)

Firmware discovery now reports gaps and recovers independent sources. Local clients coordinate conflicting configuration writes.

Added the graphical profile editor, offline x64 setup builder, packaged server and manager commands, and native CLI evidence. Added a macOS CI runner.

Added a checked migration rehearsal, a two-server conflict test, native CLI invocation checks and illustrated setup instructions.

## 1.0.0-rc.1 · Public review preview · 2026-12-12

[Source release](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.1) · [Tested commit 1df083b](https://github.com/khisanthax/Klipper-MCP/commit/1df083b2af6fc458874c8068344b05527ca6997f)

- Fixed removal when Klipper is the only Codex server. Tested removing the last entry across all nine target formats.
- Preserved comments in managed JSON settings, reused the existing shared path on reopening and made the generic Moonraker JSON input portable across schema readers.
- Added a shared graphical and headless installer for eight named client targets and generic JSON. Documented independent registration, backups, removal, native testing and optional ChatGPT transport research.
- Established public development history with 18 local MCP tools for fleet status, discovery, control, file management, diagnostics and SSH.
- Added an isolated two-printer demonstration, cross-platform simulation workflow, public review checks and an operator guide.
- Generalized history and diagnostic profiles. Separated local evidence from public reference catalogs.
- Added full-history checks, a published tool-list regression and a test for private output detection.
- Preserved the previous four development passes as sanitized entries in [the review report](REVIEW_REPORT.md). Physical write acceptance is still open.

## Earlier private development

The implementation grew from 17 to 18 tools. The predecessor suite progressed through 34, 68, 76 and 79 passing tests. No earlier public releases are implied.
