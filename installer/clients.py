"""Per-user integration targets. Detection never starts a client or changes settings."""

import os
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

from fleet.transport import LOCAL

from .profiles import parse
from .settings import NAME, Conflict, apply, decode, managed

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Runtime:
    profiles: Path
    python: Path = Path(sys.executable).absolute()
    root: Path = ROOT

    @property
    def script(self):
        return self.root / "server.py"


def saved_profile(clients):
    """Reuse a single unambiguous setting from this checkout, even across invocations."""
    paths = set()
    for c in clients:
        try:
            data = decode(c.path.read_text(encoding="utf-8-sig"), c.kind)
            entry = data[c.table][NAME]
            if entry["args"] != ["-B", str(ROOT / "server.py")]:
                continue
            path = Path(entry["env"]["KLIPPER_PROFILES"])
            if path.is_absolute() and not str(path).startswith(("//", chr(92) * 2)):
                paths.add(path)
        except (OSError, ValueError, KeyError, TypeError):
            continue
    if len(paths) == 1:
        return paths.pop()
    return None


def runtime(profiles=None, clients=()):
    path = profiles or os.getenv("KLIPPER_PROFILES") or saved_profile(clients) or LOCAL / "printers.json"
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe":
        exe = exe.with_name("python.exe")
    return Runtime(Path(path).expanduser().resolve(), python=exe.absolute())


@dataclass(frozen=True)
class Client:
    key: str
    label: str
    path: Path
    detected: bool = False
    table: str = "mcpServers"
    defaults: dict = field(default_factory=dict)

    @property
    def kind(self):
        return "toml" if self.key == "codex" else "json"

    def status(self, run):
        try:
            if not self.path.exists():
                return "No registration"
            data = decode(self.path.read_text(encoding="utf-8-sig"), self.kind)
            entries = data.get(self.table, {})
            if not isinstance(entries, dict):
                return "Invalid settings"
            if NAME not in entries:
                return "No registration"
            entry = entries[NAME]
            if not managed(entry, run.script):
                return "Name conflict"
            if not isinstance(entry.get("env", {}), dict):
                return "Invalid settings"
            if entry["args"][-1] != str(run.script) or entry.get("command") != str(run.python):
                return "Other install"
            if entry.get("env", {}).get(
                "KLIPPER_PROFILES", str(run.root / "local" / "printers.json")
            ) != str(run.profiles):
                return "Other profiles"
            if (run.profiles.parent / ".klipper-migrated").is_file() and entry.get("env", {}).get(
                "KLIPPER_DATA"
            ) != str(run.profiles.parent):
                return "Other data folder"
            return "Registered"
        except (OSError, ValueError):
            return "Check settings"


def discover(home=None, platform=None, env=None, which=shutil.which):
    home = home or Path.home()
    env = os.environ if env is None else env
    platform = platform or sys.platform

    def location(key, default):
        return Path(env.get(key) or default).expanduser()

    roaming = location("APPDATA", home / "AppData/Roaming")
    local = location("LOCALAPPDATA", home / "AppData/Local")
    mac = home / "Library/Application Support"
    config = (
        roaming
        if platform == "win32"
        else mac
        if platform == "darwin"
        else location("XDG_CONFIG_HOME", home / ".config")
    )
    desktop = config / "Claude" / "claude_desktop_config.json"
    packages = []
    if platform == "win32":
        packages = list((local / "Packages").glob("Claude_*"))
        if not desktop.exists():
            for package in packages:
                candidate = package / "LocalCache/Roaming/Claude" / desktop.name
                if candidate.is_file():
                    desktop = candidate
                    break

    def installed(name, command=None, folder=None):
        if command and which(command):
            return True
        if platform == "darwin":
            return any(
                (p / (name + ".app")).is_dir() for p in (Path("/Applications"), home / "Applications")
            )
        if platform == "win32":
            return any(
                (base / (folder or name) / (name + ".exe")).is_file()
                for base in (local / "Programs", local, location("ProgramFiles", "C:/Program Files"))
            )
        return False

    return [
        Client(
            "codex",
            "Codex",
            location("CODEX_HOME", home / ".codex") / "config.toml",
            installed("Codex", "codex"),
            "mcp_servers",
            {"startup_timeout_sec": 30, "tool_timeout_sec": 1800},
        ),
        Client(
            "claude-desktop",
            "Claude Desktop",
            desktop,
            bool(packages) or installed("Claude") or (local / "AnthropicClaude/Claude.exe").is_file(),
        ),
        Client(
            "claude-code",
            "Claude Code",
            location("CLAUDE_CONFIG_DIR", home) / ".claude.json",
            bool(which("claude")),
            defaults={"type": "stdio"},
        ),
        Client(
            "gemini",
            "Gemini CLI",
            location("GEMINI_CLI_HOME", home) / ".gemini/settings.json",
            bool(which("gemini")),
        ),
        Client(
            "copilot",
            "GitHub Copilot CLI",
            location("COPILOT_HOME", home / ".copilot") / "mcp-config.json",
            bool(which("copilot")),
            defaults={"type": "local", "tools": ["*"]},
        ),
        Client(
            "vscode",
            "VS Code · Copilot",
            config / "Code/User/mcp.json",
            installed(
                "Visual Studio Code" if platform == "darwin" else "Code", "code", "Microsoft VS Code"
            ),
            "servers",
            {"type": "stdio"},
        ),
        Client("cursor", "Cursor", home / ".cursor/mcp.json", installed("Cursor", "cursor")),
        Client(
            "windsurf",
            "Windsurf",
            home / ".codeium/windsurf/mcp_config.json",
            installed("Windsurf", "windsurf"),
        ),
    ]


def custom(path):
    return Client("other", "Other JSON client", Path(path).expanduser())


def configure(targets, run, operation, backup_dir=None):
    """Return individual successes and failures without echoing file contents."""
    errors = {}
    results = {}
    for client in targets:
        try:
            if operation != "remove":
                try:
                    parse(run.profiles.read_bytes())
                except (OSError, ValueError):
                    raise Conflict(
                        "Cannot read printer profiles. Check the selected file, format and permissions."
                    ) from None
            if client.path.expanduser().resolve() in (run.profiles, run.python, run.script):
                raise Conflict("Select a client settings file separate from the installation and profiles.")
            results[client.key] = apply(client, run, operation, backup_dir)
        except Conflict as exc:
            errors[client.key] = str(exc)
        except Exception as exc:
            errors[client.key] = f"{type(exc).__name__}. Check settings format and file permissions."
    return results, errors
