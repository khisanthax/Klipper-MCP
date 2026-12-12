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
