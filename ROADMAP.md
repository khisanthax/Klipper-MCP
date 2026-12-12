# Roadmap

The approved objective is comprehensive local Klipper and Moonraker access through a maintainable MCP server. Preserve the complete read and write paths while improving evidence and compatibility. The project remains independent of other assistant applications.

| Phase | State | Exit evidence |
| --- | --- | --- |
| Discovery and implementation | Completed | Multi-profile transport, command discovery, configuration management, administration, simulation and Codex registration |
| Critical review | Completed | Controller-aware evidence, command-path corrections, configuration verification, comparisons and trends |
| Qualification and recovery | Completed for read operations and simulation | Repeated installation tests, live reads, partial recovery and backup verification. Hardware acceptance remains separate. |
| [Public review preview](https://github.com/khisanthax/Klipper-MCP/milestone/1) | [Released v1.0.0-rc.1](https://github.com/khisanthax/Klipper-MCP/releases/tag/v1.0.0-rc.1) | [#1](https://github.com/khisanthax/Klipper-MCP/issues/1) closed after privacy review, reproducible demonstration, CI, public links and versioned release. |
| [Shared installer](https://github.com/khisanthax/Klipper-MCP/issues/9) | Clean setup and native removal audit complete for the documented subset | One runtime, a shared profile path, selectable clients, reversible settings and separate evidence for native discovery and invocation. |
| [Compatibility and qualification](https://github.com/khisanthax/Klipper-MCP/milestone/2) | Next milestone | Extend [native client checks](https://github.com/khisanthax/Klipper-MCP/issues/10) and assess optional ChatGPT access separately. Resolve or explicitly document firmware, camera, test and platform gaps before stable release. |
| [Future adapter investigations](https://github.com/khisanthax/Klipper-MCP/milestone/3) | Research backlog | Bambu Lab and resin compatibility notes only. No adapter implementation authorized. |

## Compatibility delivery

Implemented the compatibility fixtures in [#2](https://github.com/khisanthax/Klipper-MCP/issues/2). The simulated variants exercise missing registries, help omissions, template inference and unrestricted dispatch. Continue with [Windows setup](https://github.com/khisanthax/Klipper-MCP/issues/11), [distribution and concurrency](https://github.com/khisanthax/Klipper-MCP/issues/12) and [migration](https://github.com/khisanthax/Klipper-MCP/issues/13). Review the remaining work in [known issues](KNOWN_ISSUES.md) and the [test plan](TEST_PLAN.md).

No stable release is scheduled. The preview demonstrates software behavior. Hardware acceptance, diagnostic accuracy and the remaining native client checks are open. See [#10](https://github.com/khisanthax/Klipper-MCP/issues/10) for the client qualification checklist.

The first desktop editor and offline x64 build passed an isolated local rehearsal. Next verify packaged deployment parity, screenshots and three-platform workflows before releasing the next preview.

[Beginner instructions](docs/QUICKSTART.md) include both tabs and a synthetic discovery result. The [three platform jobs](https://github.com/khisanthax/Klipper-MCP/actions/runs/48989159124) passed the wheel and uvx checks. Continue the release audit and verify the migration.

### Migration and qualification

[#2](https://github.com/khisanthax/Klipper-MCP/issues/2) closed after split-query, partial-registry and object-only checks. A copy of the existing deployment matched the installed candidate in [migration](docs/MIGRATION.md). Four native CLI hosts reached two fixtures. Next verify release assets and public downloads. Desktop qualification continues under [#10](https://github.com/khisanthax/Klipper-MCP/issues/10). The [license decision](docs/LICENSING.md) stays with the owner.
