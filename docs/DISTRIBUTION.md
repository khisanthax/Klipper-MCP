# Package and distribution checks

The Windows [first-run guide](QUICKSTART.md) covers the standalone installer. The same source also builds a platform-independent Python wheel and source archive. Native dependencies still need wheels compatible with the interpreter and OS. The tested baseline uses Python 3.13. Linux graphical sessions may need a separate Tk package.

## Try the release wheel

Download the [Python wheel](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/klipper_fleet_mcp-1.0.0rc5-py3-none-any.whl) and verify its [checksum](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/SHA256SUMS.txt). The [source archive](https://github.com/khisanthax/Klipper-MCP/releases/download/v1.0.0-rc.5/klipper_fleet_mcp-1.0.0rc5.tar.gz) is available separately. In the download directory on Windows, Linux or macOS, use [uv tools](https://docs.astral.sh/uv/guides/tools/) to try the manager without changing any configuration.

```sh
uvx --isolated --from ./klipper_fleet_mcp-1.0.0rc5-py3-none-any.whl klipper-mcp-setup list
```

For persistent user registrations, install once into a managed environment.

```sh
uv tool install ./klipper_fleet_mcp-1.0.0rc5-py3-none-any.whl
klipper-mcp-setup
```

The manager points clients at the installed interpreter. A temporary uvx environment can disappear. Avoid using an ephemeral environment for permanent registrations. The server command `klipper-fleet-mcp --profiles "/absolute/path/printers.json"` communicates over stdio and waits for MCP messages. It has no interactive command prompt. A host may instead launch `uvx` with separate arguments `--from`, the absolute wheel path, `klipper-fleet-mcp`, `--profiles` and the absolute profile path. Keep that wheel in place. The first launch can download runtime dependencies. Use **Remove** on the affected clients before running `uv tool uninstall klipper-fleet-mcp`.

## Reproduce a build

From a clean source checkout and a dedicated Python environment run the following.

```sh
python -m pip install -r requirements.lock
python -m pip install build twine uv
python -m build
python -m twine check --strict dist/*.whl dist/*.tar.gz
python -m scripts.package_check
```

The package check launches the installed manager and a real server outside the source tree via uvx, enumerates 18 tools and reads both simulated printers. CI runs on Windows, Ubuntu and macOS. The public Python index was checked for the project name. An absent listing is no guarantee of name availability. No package was uploaded and no name has been reserved. Use the wheel from this repository. Before any future upload, review ownership, licensing and metadata, validate on [TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/) and configure [Trusted Publishing](https://docs.pypi.org/trusted-publishers/) for a protected release workflow.

On a Windows x64 build host use the full CPython 3.13 installation with Tk, the locked runtime and Inno Setup 6. Run `python -m scripts.windows` then `python -m scripts.windows_check`. Run the [upgrade rehearsal](../TEST_PLAN.md#windows-upgrade-rehearsal) with the previous installer. The builder checks the official embedded Python checksum, includes the Tk runtime and package notices, omits generated wrappers and compiles a per-user setup. The isolated test suppresses Start menu and uninstall registry changes. It installs twice, uses a system-only PATH, loads Tk, checks client registration, calls the simulator and uninstalls. A normal interactive installation includes Windows shell integration. No signing key is included.
