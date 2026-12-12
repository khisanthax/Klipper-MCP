# Setting up AI clients

For the [Windows installer](QUICKSTART.md), open Klipper MCP from Start and use the AI clients tab. For a [wheel installation](DISTRIBUTION.md), launch `klipper-mcp-setup`. The source instructions below are for a local checkout.

Use one checkout, one Python environment, one `server.py` and a single absolute profile path. Each stdio client starts its own process. The server has no dependency on a specific AI product, model, account or cloud service. Clients may have their own sign-in, policy and trust requirements. [Check the evidence for your client](../CAPABILITY_MATRIX.md#ai-client-compatibility).

## Graphical installation

1. Install Python 3.13 with Tk support. On Linux the distribution may package Tk separately. Clone the repository into its permanent location. Run `python install.py` from that folder, or `.\install.ps1` on Windows. The first run downloads the locked dependencies into `.venv`. Use `python install.py --skip-register` for dependencies alone.
2. Choose a printer profile file. The installer offers `local/printers.json`, creating an example there on first graphical setup if needed. Replace its reserved example addresses before contacting printers. Browse to an existing profile file to reuse it. The installer writes only its path into client settings. The manager reuses a single unambiguous custom path from registrations in this checkout. If registrations disagree, choose a path explicitly. `KLIPPER_PROFILES` overrides the initial selection. Avoid saving secrets in profiles. Keep credential environment variables available to the relevant child processes.
3. Close the clients you want to change. Detection uses executables on PATH, common application locations and existing settings. “Settings found” can indicate a previous installation. VS Code detection confirms only the editor. The checkboxes start empty. Select clients, verify their settings file paths and use **Choose** for a custom location or a non-default profile. Select **Other JSON client** only for a client supporting the `mcpServers` stdio format.
4. **Register** adds `klipper_fleet`. A matching entry is unchanged. **Update** repoints only selected, recognized entries to this installation and the chosen profile path. Use it on all registered clients when moving profiles together. **Remove** deletes only the chosen registration, leaving the server, other clients, profiles and backups in place. Review the paths in the confirmation dialog. A failure in one client does not roll back successful changes in others.
5. Restart each affected client. Check its MCP panel, approve the server only in a trusted workspace and list its tools. Confirm the presence of `fleet_status`. Ask for status, verify the expected printer names and read any errors. Listing tools and receiving a valid result are separate checks. If an action times out, inspect state before retrying. Use expected_sha256 for stale edits. Cooperating processes on this account reject overlapping file writes to the same base URL.

## Command line

After installation, activate the checkout's environment with `.\.venv\Scripts\Activate.ps1` on Windows or `. .venv/bin/activate` on Unix. The following commands are independent examples. Choose only the desired targets. Supply an existing profile file or set up `local/printers.json` first.

```sh
python -m installer list
python -m installer register --clients codex claude-desktop claude-code gemini
python -m installer register --clients copilot vscode cursor windsurf
python -m installer register --clients other --config "/path/to/mcp.json"
python -m installer update --clients gemini cursor --profiles "/path/to/printers.json"
python -m installer remove --clients cursor
```

Use `--config` with one client to override its settings path, including on later updates and removals. `python -m installer` reopens the manager. Windows `.\install.ps1 -Codex` provides single-client setup. `-SkipRegister` and `-EnvironmentDirectory` remain available. To update shared code, stop connected clients, run `git pull --ff-only` followed by `python install.py --skip-register` and restart them. Registration changes are needed only if paths or configuration need updating. When relocating, use Update while the previous checkout can still be recognized or remove its registration before moving it.

## Where settings live

| Client and reference | Default user file | Registration |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/mcp/) | `~/.codex/config.toml` or `CODEX_HOME/config.toml` | `mcp_servers` in TOML, 30 s startup and 1,800 s tool timeout defaults |
| [Claude Desktop](https://modelcontextprotocol.io/docs/develop/connect-local-servers) | `<app data>/Claude/claude_desktop_config.json` | `mcpServers`. Check the path in Developer settings, especially for packaged Windows apps. |
| [Claude Code](https://code.claude.com/docs/en/mcp) | `~/.claude.json` | User `mcpServers` with type `stdio`. Existing projects stay intact. |
| [Gemini CLI](https://geminicli.com/docs/tools/mcp-server/) | `~/.gemini/settings.json` | `mcpServers` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers) | `~/.copilot/mcp-config.json` | `mcpServers` with type `local` and all tools by default |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) | `<app data>/Code/User/mcp.json` | `servers` with type `stdio` and support for JSON comments |
| [Cursor](https://cursor.com/docs/context/mcp) | `~/.cursor/mcp.json` | `mcpServers` |
| [Windsurf](https://docs.windsurf.com/windsurf/cascade/mcp) | `~/.codeium/windsurf/mcp_config.json` | Legacy `mcpServers` layout. Verify in the installed version. Vendor documentation has moved. |
| Other compatible local clients | Explicit path | `mcpServers` with `command`, `args` and `env` |

Application data means `%APPDATA%` on Windows, `~/Library/Application Support` on macOS or `$XDG_CONFIG_HOME` (default `~/.config`) on Linux. A path convention does not imply native availability on every OS. Custom layouts, remote workspaces and managed clients may require a different path or policy. For manual setup, use the absolute environment Python executable, two separate arguments `-B` and the absolute path to `server.py`, and an environment variable `KLIPPER_PROFILES` containing the absolute JSON profile path. Never put shell quoting inside individual arguments.

## Recover settings

Existing settings are backed up before replacement under `~/.klipper-mcp/client-backups/`. Treat these full snapshots as sensitive. Keep them outside Git. For a conflict or invalid file, inspect locally and resolve it in the client, then refresh. For recovery, close the affected app, save its current settings separately and compare against the timestamped backup. Restore only the relevant changes if other settings have since changed. Backups of settings and printer configuration backups serve different purposes. The manager never removes a client application.

## ChatGPT is optional

The [ChatGPT connection guide](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) describes remote MCP connections. This installer cannot make ChatGPT launch a local stdio command by editing a desktop file. No local HTTP server, public endpoint or tunnel is started.

The [Secure MCP Tunnel guide](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels/) describes a private route with an outbound tunnel client. A separately authorized operator could associate the tunnel with the intended workspace, configure its local stdio target with the same absolute executable, arguments and profile environment, and connect the workspace app. Check account eligibility, workspace policy, authentication and the available tool controls first. The host account may have SSH access and control of physical equipment. Keep tunnel credentials separate. Use a fixture-only account and synthetic profiles for qualification. Verify tool discovery, one status call and disconnection before considering any real deployment. No tunnel was provisioned or qualified in this preview.

## Desktop evidence

The [Windows editor test](../TEST_PLAN.md#desktop-and-service-qualification) found the global entry in Code/User/mcp.json stopped on first launch. Starting it from the editor enabled 18 tools and both simulated status results. Cursor populated 18 tool definitions from .cursor/mcp.json while signed out, with no observed invocation. Claude Desktop and Windsurf were unavailable on the test host. Each result applies only to the client and version in the [compatibility matrix](../CAPABILITY_MATRIX.md#ai-client-compatibility).
