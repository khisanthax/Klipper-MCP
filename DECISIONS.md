# Decisions

## Public development record

The private predecessor contained fleet-specific history and qualification artifacts. A fresh repository preserves the software and sanitized findings while keeping original equipment records and commit objects separate. Public development and review happen in this repository. Field inventories, logs and connection profiles remain local. Only manually reviewed aggregate measurements appear in the public report.

## Transport and scope

Use the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) and [Codex stdio integration](https://developers.openai.com/codex/mcp/). A local process with one HTTP pool per printer supports many profiles without another network service. A scoped WebSocket supplies subscriptions, ordered follow-up calls and G-code broadcasts. Retain existing SSH aliases for gaps such as journals and configuration history. Never retry a command automatically after uncertain dispatch.

The review considered [mcp-raker](https://github.com/lexfrei/mcp-raker), [klipper-mcp](https://github.com/MaxEllis/klipper-mcp) and [mcp-printer](https://github.com/Villocity-Labs/mcp-printer). Maintain a standalone implementation to combine dynamic macro and controller evidence, batch reads, SSH routes and per-machine recovery without tying the release to another application. The server is independent of Klippy Assistant.

## Discovery and evidence

[Klipper's command reference](https://www.klipper3d.org/G-Codes.html) and [status reference](https://www.klipper3d.org/Status_Reference.html) inform the catalog. Merge live command identifiers, help descriptions and macro definitions. Keep unknown arguments explicit. Expose arbitrary G-code and Moonraker calls even for commands missing from the catalog. Review [Moonraker transports](https://moonraker.readthedocs.io/en/latest/external_api/introduction/), [script completion](https://moonraker.readthedocs.io/en/latest/external_api/printer/) and [file operations](https://moonraker.readthedocs.io/en/latest/external_api/file_manager/) when extending controls.

Discover the active filament controller through live objects. Installed packages and archived files can conflict with current configuration. Treat [Happy Hare](https://github.com/moggieuk/Happy-Hare/wiki/Command-Reference) and [AFC](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On) as different interfaces. A spool assignment, a gate selection, physical presence and tool feed are different observations. The server does not take ownership of consumption reporting.

## Future compatibility

Review [Bambuddy's supported printer reference](https://wiki.bambuddy.cool/reference/printers/) for possible P3C and AMS 3P integration. Keep tray assignment and active feed separate. For the Saturn 4 Ultra 12K investigate firmware-specific protocol support against [Saturn client research](https://github.com/JacobZwang/elegoo-saturn-4-ultra) and [Cassini](https://github.com/vvuk/cassini). Share profile and reporting code only where the semantics match. Both topics remain research-only backlog items.

## One installation for multiple applications

Keep the SDK server independent of the AI host. The installer owns one named entry and leaves client policy, environment additions, custom timeouts and unrelated servers intact. A local file picker covers nonstandard locations. Each client manages its own stdio process, so adding another application needs no server copy. Connection evidence belongs in the [compatibility matrix](CAPABILITY_MATRIX.md#ai-client-compatibility). OpenAI's optional tunnel requires separate account and data-access decisions. No network relay is enabled by installing Klipper MCP.
