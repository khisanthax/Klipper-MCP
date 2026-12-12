"""Windows desktop qualification using a disposable editor extension test and loopback only."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from threading import Thread

from installer.clients import Runtime, configure, discover
from scripts.demo import SimulatedMoonraker, ThreadingHTTPServer

# Use only the public editor API. The operator starts the named server in the picker.
# The extension is a test entry point, never installed on the user's profile.
TEST = """
const v = require('vscode'), fs = require('fs'), path = require('path');
const home = path.dirname(__dirname);
const save = data => fs.writeFileSync(path.join(home, 'result.json'), JSON.stringify(data));
const delay = ms => new Promise(r => setTimeout(r, ms));
exports.activate = () => {};
exports.run = async () => {
  if (require('os').homedir().toLowerCase() !== home.toLowerCase()) throw Error('Unexpected editor home');
  const installed = fs.existsSync(path.join(home, 'registered'));
  const report = {api: v.version, count: 0, called: false,
                  copilotChatExtension: !!v.extensions.getExtension('GitHub.copilot-chat')};
  await delay(4000);
  if (installed && (await v.commands.getCommands(true)).includes('workbench.mcp.listServer'))
    v.commands.executeCommand('workbench.mcp.listServer');
  for (let i = 0; i < (installed ? 60 : 12); i++) {
    const tools = (v.lm?.tools || []).filter(t => t.name.includes('klipper_fleet'));
    report.count = Math.max(report.count, tools.length);
    const status = tools.find(t => t.name.endsWith('fleet_status'));
    if (installed && status) {
      const result = await Promise.race([
        v.lm.invokeTool(status.name, {input: {}, toolInvocationToken: undefined}),
        delay(20000).then(() => null)
      ]);
      report.called = (result?.content || []).some(part => {
        try {
          const data = typeof part.value === 'string' ? JSON.parse(part.value) : part.value;
          return data?.printers?.bench?.job === 'standby' && data?.printers?.enclosed?.job === 'printing';
        } catch { return false; }
      });
      break;
    }
    await delay(1000);
  }
  save(report);
};
"""


def environment(home):
    keep = (
        "SYSTEMROOT",
        "WINDIR",
        "COMSPEC",
        "SYSTEMDRIVE",
        "PROGRAMFILES",
        "PROGRAMFILES(X86)",
        "PATHEXT",
        "PROCESSOR_ARCHITECTURE",
        "NUMBER_OF_PROCESSORS",
    )
    system = os.environ["SYSTEMROOT"]
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env.update(
        HOME=str(home),
        USERPROFILE=str(home),
        HOMEDRIVE=home.drive,
        HOMEPATH=str(home)[2:],
        APPDATA=str(home / "Roaming"),
        LOCALAPPDATA=str(home / "Local"),
        TEMP=str(home / "temp"),
        TMP=str(home / "temp"),
        PATH=system + r"\System32;" + system,
    )
    for key in ("APPDATA", "LOCALAPPDATA", "TEMP"):
        Path(env[key]).mkdir(exist_ok=True)
    return env


def check(app, exe, bundle, home, server):
    env = environment(home)
    data = home / "Roaming" / ("Code" if app == "vscode" else "Cursor")
    ext = home / "probe"
    ext.mkdir()
    (ext / "package.json").write_text(
        json.dumps(
            {
                "name": "klipper-verification",
                "publisher": "localtest",
                "version": "0.0.1",
                "engines": {"vscode": "^1.90.0"},
                "main": "./test.js",
            }
        )
    )
    (ext / "test.js").write_text(TEST, encoding="utf8")
    profile = home / "printers.json"
    profile.write_text(
        json.dumps(
            {k: {"url": f"http://127.0.0.1:{server.server_port}/{k}"} for k in ("bench", "enclosed")}
        )
    )
    run = Runtime(profile, bundle / "python.exe", bundle)
    target = next(c for c in discover(home=home, env=env, which=lambda _: None) if c.key == app)
    if (
        not target.path.resolve().is_relative_to(home)
        or not run.script.is_file()
        or not run.python.is_file()
    ):
        raise ValueError("Expected an isolated target and installed Windows bundle.")
    marker, result = home / "registered", home / "result.json"
    reports = {}
    for op in ("register", "remove"):
        ok, errors = configure([target], run, op, home / "backups")
        if errors or app not in ok:
            raise RuntimeError(f"{op} failed in disposable home")
        if op == "register":
            marker.touch()
            if app == "vscode":
                print("In VS Code choose klipper_fleet and Start Server. Do not sign in.", flush=True)
            else:
                print("Wait for Cursor discovery in the disposable session. Do not sign in.", flush=True)
        else:
            marker.unlink()
            result.unlink(missing_ok=True)
        server.hits.clear()
        subprocess.run(
            [
                exe,
                "--user-data-dir",
                data,
                "--extensions-dir",
                home / "extensions",
                "--extensionDevelopmentPath=" + str(ext),
                "--extensionTestsPath=" + str(ext / "test.js"),
                "--new-window",
                "--skip-welcome",
                "--skip-release-notes",
                "--disable-updates",
            ],
            cwd=home,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=150,
            check=True,
        )
        report = json.loads(result.read_text())
        report["settings"] = target.status(run)
        report["queries"] = len(server.hits)
        if app == "cursor":
            # Cached schemas are discovery evidence only in the first, clean session.
            if op == "register":
                schemas = {
                    p.stem
                    for p in home.glob(".cursor/projects/*/mcps/user-klipper_fleet/tools/*.json")
                    if json.loads(p.read_bytes()).get("name") == p.stem
                }
                report["schemas"] = len(schemas)
                report["status_schema"] = "fleet_status" in schemas
            else:
                report["cached_status_file"] = any(
                    home.glob(".cursor/projects/*/mcps/user-klipper_fleet/tools/fleet_status.json")
                )
        report["both_paths"] = set(server.hits) == {
            f"/{name}/printer/objects/query" for name in ("bench", "enclosed")
        }
        print(op, json.dumps(report), flush=True)
        reports[op] = report
    first, last = reports.values()
    return (
        first["settings"] == "Registered"
        and first["count"] == 18
        and first["called"]
        and first["both_paths"]
        and first["queries"] == 2
        and last["queries"] == last["count"] == 0
        and last["settings"] == "No registration"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", choices=("vscode", "cursor"))
    parser.add_argument("executable", type=Path)
    parser.add_argument("bundle", type=Path)
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("This test expects the Windows desktop executables.")

    class Handler(SimulatedMoonraker):
        def do_POST(self):
            self.server.hits.append(self.path)
            super().do_POST()

    with (
        tempfile.TemporaryDirectory(prefix="klipper-editor-") as tmp,
        ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server,
    ):
        server.hits = []
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            passed = check(
                args.app,
                args.executable.resolve(strict=True),
                args.bundle.resolve(strict=True),
                Path(tmp).resolve(),
                server,
            )
        finally:
            server.shutdown()
    if not passed:
        raise SystemExit("Incomplete native discovery, invocation or removal. Do not claim qualification.")


if __name__ == "__main__":
    main()
