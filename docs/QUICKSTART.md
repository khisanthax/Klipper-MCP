# Connect your first printer

## 1. Install on Windows

[Download Klipper MCP for Windows x64](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/Klipper-MCP-1.0.0rc5-Windows-x64.exe) from [release candidate 5](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.5). The ZIP named Source code is for development. The setup includes Python, the graphical interface and all required runtime packages. You do not need to install Git, Python, pip or a compiler.

The preview is unsigned. Check that the download came from the project release. To check integrity, open PowerShell in Downloads and run `Get-FileHash .\Klipper-MCP-1.0.0rc5-Windows-x64.exe`. Compare the SHA-256 value with the [release checksum file](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/SHA256SUMS.txt). If your computer blocks unsigned apps, follow your organization's policy.

Double-click setup, keep the default location and choose **Install**. Open **Klipper MCP** from the last screen or from the Start menu. It installs for your account. Existing users should [review migration](MIGRATION.md) before changing an existing registration.

## 2. Add and test a printer

If the first screen is blank, that is expected. You can leave **Shared profiles** at its default. The first save creates this file for you.

1. Open the **Printers** tab and choose **+ Add printer**. Enter a short, unique name such as `workbench`. Use letters, numbers, underscores or dashes.
2. Enter your Moonraker base address, for example `http://printer.local:7125`. Replace this example with the address for your printer. Omit the web interface page, query and password. Use the correct port for each controller.
3. Leave the remaining boxes empty for an ordinary trusted connection. Choose **Test & discover**. This reads Moonraker, controller state, commands, macros and object counts. It does not save the form, heat, move, home or start a job.
4. Check for **Moonraker connected** and the Klipper state. If the controller is disconnected, check its status in your normal printer interface. Incomplete sources mean that some names or parameters may be missing.
5. Choose **Save printer**. Repeat for the next printer. Select an existing printer to change it. **Remove selected** deletes its local entry after confirmation and leaves the printer itself untouched.

![Windows printer tab showing a successful read of the synthetic workbench](images/printers.png)

The capture shows a loopback simulator and disposable settings. Enter your own printer address. The displayed counts will vary.

### If authentication or SSH is needed

- For Moonraker authentication, use a **variable name** such as `WORKBENCH_API_KEY` or `WORKBENCH_BEARER` in the corresponding box. Store the value privately in the environment of the manager and the client that launches the server. On Windows, search for **Edit environment variables for your account**, create the user variable and restart both applications. Some clients require explicit environment forwarding. Never put a key or password in the address or profile form.
- For optional host administration, use an existing OpenSSH alias or `user@host`. When using a jump host, enter the route that can reach that destination. Choose **Test SSH** to run a noninteractive connection check. SSH needs an existing trusted host key and key-based access. No private key is imported. Basic Moonraker operation does not require SSH.
- Keep **Config entry file** blank for `printer.cfg`. Use a path relative to the controller's config directory if you need a different entry file.

## 3. Connect your AI application

Close the app you intend to configure. Open the **AI clients** tab and check only the clients you want to use. Review the settings paths. Choose **Register**, confirm, then reopen your AI application. Detection establishes that an app may be present. [Check native compatibility](../CAPABILITY_MATRIX.md#ai-client-compatibility) for tested behavior.

![Windows AI clients tab with two selections and disposable settings](images/clients.png)

**If VS Code shows Stopped**, open the Command Palette with Ctrl+Shift+P on Windows. Choose **MCP: List Servers**, then **klipper_fleet** and **Start Server**. Check the executable and settings location against the installation you chose. The [VS Code reference](https://code.visualstudio.com/docs/agent-customization/mcp-servers) explains the trust prompt. The tested editor discovered 18 tools. Copilot chat needs separate verification.

If a client shows **Registered** but offers no tools, first restart that application. Verify its active profile, server status and tool permissions. A successful registration only tells you the settings were written. If a printer reports a missing credential, check that the application can access the named variable and restart it. Never send the value to the assistant.

Start a new conversation with your client and ask “Use fleet_status to tell me which printers are idle. Do not send any commands.” Check the printer names and current jobs against your normal printer interface. A connection error for one device can appear alongside successful results for others. These clients can send commands and access configured hosts. Keep tool permissions limited to trusted sessions.

## 4. Update, recover or remove

- To install a newer build, quit connected applications and the manager, then install over the same directory. Reopen the manager. Use **Update** for selected registrations if the command or profile path changed.
- For a standard installed copy, the shared file lives under `%USERPROFILE%\.klipper-mcp\printers.json`. Use **Browse** to select an existing file. Choose **Reload** to discard pending edits and load the latest saved settings. If another window saved first, reload and review its changes before applying your edit.
- Previous profile and client files are kept privately under `.klipper-mcp\profile-backups` and `.klipper-mcp\client-backups` in your home folder. Close the apps, retain a copy of current settings and restore a known-good snapshot if necessary.
- For removal, use the **AI clients** tab to select registrations and click **Remove** before uninstalling Klipper MCP from Windows **Installed apps**. Shared profiles and backups remain available. Remove them separately only if you no longer need them.

See [detailed client settings](CLIENTS.md) and [tool examples](OPERATIONS.md).

## If Test & discover fails

| What you see | What to check |
| --- | --- |
| Authentication required (401) | Check the variable name, set its value privately and restart the manager and AI app. Never paste a key into chat. |
| Access denied (403) | Review the permissions for the connection with the printer administrator. |
| Address, redirect or port | Use the final Moonraker base address. Remove dashboard pages and fragments. A browser displaying the printer UI alone does not confirm the API address. |
| Service unavailable (502, 503 or 504) | Check whether Moonraker and any web proxy are running. |
| Connection timed out | Confirm the host is reachable on your network. Repeat the read-only test after the connection recovers. |
| Cannot read printer profiles | Return to **Printers**, browse to the shared file and choose **Reload**. Check the selected file before changing registrations. Client removal remains available even if the profiles are damaged. |

A successful connection test does not save your edits. Choose **Save printer** before connecting the AI client. If an existing profile file is empty, add a printer before trying a status request.

## Already running RC4?

Follow the [upgrade and rollback steps](MIGRATION.md#rc4-to-rc5) before opening setup. Close the entire AI application first. A new chat in an old application can keep an earlier server running. Keep your existing printer profiles and client registrations.
