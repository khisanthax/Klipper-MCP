# Rehearse a migration without replacing the working server

Use a separate destination and leave the current server registration in place until you have checked it. Close the printer editor and avoid edits during the copy. The commands below run on a Windows installation of this preview. Set `$old` to the original checkout containing `server.py`, `fleet` and `local`. Use a fresh private destination outside both checkouts.

```powershell
$python = Join-Path $env:LOCALAPPDATA 'Programs\Klipper MCP\python.exe'
$old = 'D:\example\previous-checkout'
$stage = Join-Path $HOME '.klipper-mcp\transition'
& $python -B -m installer.legacy $old $stage
```

The installed interpreter reads two known history settings from the previous source as data. It never imports or runs that source. It copies the local tree, verifies SHA-256 manifests, checks indexed backup blobs and rechecks the original for changes. It refuses an existing destination. Keep this copy private. If history depended on old built-in defaults, the candidate receives explicit settings and the exact original file stays in `printers.before-migration.json`. Existing explicit fields win. An unknown archive location stops migration. The older server, source files and live client registration remain unchanged.

For a byte-identical data-only copy with no translation, use `installer.migrate` with the old **local directory** and a fresh target. When testing a data-only copy, explicitly set both `KLIPPER_DATA` and `KLIPPER_PROFILES` in the isolated client. A plain copy cannot reproduce hardcoded defaults by itself.

## Check before switching

1. Retain the original checkout, environment and settings. Record the server command and current tool list privately. Do not post a settings backup or any per-printer output.
2. In a separate test client settings file, register the staged profiles. The migration marker makes the manager set the shared data directory for backups and local discovery hints. Use an inactive client settings path for the rehearsal.

```powershell
$shadow = Join-Path $stage 'test-client.json'
& $python -B -m installer register --clients other --config $shadow --profiles (Join-Path $stage 'printers.json')
```

3. Use an isolated MCP client such as Inspector with that configuration to list tools, call `fleet_status` and compare each controller with the original. Compare the 18 tools and arguments, advertised commands and macros, loaded objects, known macro bodies, active controller types, backup IDs and a read-only history entry where available. Check the original settings still match the saved bytes. Investigate any missing data before proceeding. Do not send scripts, restore files or restart printers during this test.
4. Rehearse **Update** on a copy of an existing client file using `--config`. Confirm only the chosen registration changed. Confirm the automatic settings backup restores the original bytes. A test profile or settings file may contain private information. Keep the test directory in the same protected account.

## Switch and rollback

After a successful comparison and a deliberate decision to switch, close the AI clients, select the new `printers.json` using **Browse** and choose **Update** for only the intended registrations. Check the displayed server and profile destinations. Restart one client and repeat the read-only checks. Avoid running independent writers in the old and new installations at once. Old versions do not participate in the new file locks.

If a check fails, close the affected client and restore its saved server entry or its exact settings backup from `.klipper-mcp\client-backups`. Preserve any unrelated later changes. Restart and repeat status on the original. Keep both profile trees and all backups until parity is confirmed. Never automatically replay an interrupted printer command.

## Check the data directory as well as the profile path

For a prepared legacy copy, **Other data folder** means the client points at the profile but its data binding differs from the marked destination. This can hide the expected backups and discovery hints. Inspect the separate test client first. Choose **Update** only in the disposable registration, then verify its profile and data directory together. Do not update the working client during rehearsal.

## Verify the client after switching

A saved setting alone cannot establish which program a running client uses. A conversation opened before an update can continue using its existing child process. Finish pending work and quit older clients before issuing new writes. Open a fresh session with the saved settings, without test profile overrides. Repeat independently in a second fresh session.

1. Match the child interpreter and server script to the intended installation. On Windows, check the process tree and command line locally. Keep paths and process details private. Check the installed package version and compare the installer checksum with the release.
2. List the tools in each fresh client. With permission for live reads, ask for `fleet_status` and verify every expected profile has a current controller state without a query error. Check `configuration` with action `backups` for each profile. An empty list may indicate an incorrect data directory.
3. Compare loaded macro definitions, commands and objects, MMU controllers and declared lanes, recent jobs and configured archive routes. A drive or selector object can be separate from a spool lane. Compare the controller's declared list with the client view before any assignment. Service availability alone cannot verify a physical mapping.
4. If results diverge, keep the earlier installation, both data directories and settings backups. Check for old sessions and incorrect paths first. Use the [rollback procedure](#switch-and-rollback) if the replacement lost required functionality. Retain newer data before reverting.

See [the RC4 field audit](../REVIEW_REPORT.md#23--rc4-post-installation-field-audit) for an example of read-only acceptance.

## RC4 to RC5

An RC4 Windows installation already has the correct profile format. No printer edits, data conversion or new registration should be necessary. The program folder and the profile folder serve different purposes. Keep the existing profile and data locations even if their names contain an older version.

1. Keep [RC4 setup and its checksum](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.4) for rollback. Save a private copy of client settings, profiles and the entire associated data directory including backups. Confirm that all paths and backup IDs are recorded. Store these copies outside the application directory.
2. Once ready to switch, finish pending work and fully exit every connected AI host. Check the [RC5 download and checksum](QUICKSTART.md). Install into the existing **program** folder. Leave the profile file and registrations alone. Decline any offer to replace an existing profile.
3. Reopen a client from a full exit. Check the launched version, all 18 tools, profile names, live status, backup IDs, archive and controller access. For a known long job, check a short interval enclosing its end and compare ID and status with history. Missing logs do not invalidate a job record. Stop before any writes if a check fails.
4. **Rollback** by closing clients, uninstalling RC5 and reinstalling the verified RC4 executable into the same program folder. Leave the external settings and data in place. Installing the old installer directly over RC5 can leave metadata from both versions. Compare settings and data with the saved copies. Preserve newer changes and restore only what is missing. Repeat read checks and use the [RC4 time workaround](OPERATIONS.md#short-incident-windows). Never restore printer files as part of a desktop rollback.

## RC5 to RC6

Save the current client settings, complete shared data directory and verified [RC5 installer](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.5). Confirm the new installer checksum. Close all hosts before an in-place update. Retain existing data paths and profiles. RC6 removes known prior wheel metadata. Restart clients fully and check the running program, 18 interfaces and live connections. On native MMS compare slot readings against query_objects. Treat missing fields as unknown.

For full rollback exit clients, preserve newer data and settings, uninstall the registered RC6 and reinstall the verified RC5 package in its original directory. Repeat read checks. For a staged switch see [separate program directories](#separate-program-directories).

## Separate program directories

If setup was deliberately staged in a new folder while an old host was open, fully quit and reopen all clients before any writes. Check the running interpreter and script. Both versions share a Windows installer identity. Avoid the old uninstaller in the retained folder.

To reverse just the client switch, close clients and save current settings and data. Restore the previous server command and arguments from the private copy, preserving current data paths and unrelated edits. Verify the retained runtime and repeat the read checks above. For a full Windows rollback, remove the registered newer installation first, reinstall the verified prior version into its original program folder and confirm the shortcut and client paths. Keep newer data. No printer restore is required.
