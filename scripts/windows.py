"""Build an offline x64 installer with CPython, Tk and the pinned runtime wheels."""

import hashlib
import importlib.metadata
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf8"))["project"]["version"]
ZIP = "python-3.13.17-embed-amd64.zip"
CHECKSUM = "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"


NOTICES = {
    "Tcl.txt": (
        "https://raw.githubusercontent.com/tcltk/tcl/core-8-6-15/license.terms",
        "c0a69a2bfd757361ec7e6143973b103c90409316b49e9c88db26ad6388e79f16",
    ),
    "zlib.txt": (
        "https://raw.githubusercontent.com/madler/zlib/v1.3.1/LICENSE",
        "845efc77857d485d91fb3e0b884aaa929368c717ae8186b66fe1ed2495753243",
    ),
    "OpenSSL.txt": (
        "https://raw.githubusercontent.com/openssl/openssl/openssl-3.0.18/LICENSE.txt",
        "7d5450cb2d142651b8afa315b5f238efc805dad827d91ba367d8516bc9d49e7a",
    ),
    "Inno.txt": (
        "https://jrsoftware.org/files/is/license.txt",
        "2e5346868c2a18434489824e11d65c3031620f792fefc415d05f19cd441abf5c",
    ),
}


def payload(dest):
    temp = ROOT / "local"
    temp.mkdir(exist_ok=True)
    archive = temp / ZIP
    if not archive.exists():
        urllib.request.urlretrieve("https://www.python.org/ftp/python/3.13.17/" + ZIP, archive)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != CHECKSUM:
        raise ValueError("Check the Python archive against the published SHA-256.")
    with ZipFile(archive) as z:
        z.extractall(dest)
    folder = dest / "notices"
    folder.mkdir()
    for name, (url, checksum) in NOTICES.items():
        cache = temp / name
        if not cache.exists():
            urllib.request.urlretrieve(url, cache)
        if hashlib.sha256(cache.read_bytes()).hexdigest() != checksum:
            raise ValueError("Review upstream notice changes before rebuilding")
        shutil.copyfile(cache, folder / name)
    base = Path(sys.base_prefix)
    for file in ["_tkinter.pyd", "tk86t.dll", "tcl86t.dll", "zlib1.dll"]:
        shutil.copyfile(base / "DLLs" / file, dest / file)
    for file in ["tcl/tcl8.6", "tcl/tk8.6", "tcl/tcl8", "Lib/tkinter"]:
        shutil.copytree(
            base / file,
            dest / file,
            ignore=shutil.ignore_patterns("*.pyc", "__pycache__", "demos", "test", "tests"),
        )
    # Use explicit search paths. No pip, network bootstrap, user site or repository required at runtime.
    (dest / "python313._pth").write_text(
        "python313.zip\n.\nLib\npackages\npackages/win32\npackages/win32/lib\npackages/pywin32_system32\n",
        encoding="ascii",
    )
    pkgs = dest / "packages"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--no-compile",
            "--only-binary=:all:",
            "--target",
            pkgs,
            "-c",
            ROOT / "requirements.lock",
            "mcp",
            "websockets",
            "httpx",
            "tomlkit",
            "pydantic",
        ],
        check=True,
    )
    # Discard pip-generated wrappers, including their machine-specific interpreter paths.
    for folder in (
        "bin",
        "Scripts",
        "adodbapi",
        "pythonwin",
        "isapi",
        "win32comext",
        "win32com",
        "win32/Demos",
        "win32/test",
    ):
        path = pkgs / folder
        if path.is_dir() and path.resolve().is_relative_to(pkgs.resolve()):
            shutil.rmtree(path)
    for file in pkgs.rglob("*.pyc"):
        file.unlink()
    if any(pkgs.rglob("direct_url.json")):
        raise ValueError("Direct URL metadata in payload")
    notices = []
    for dist in importlib.metadata.distributions(path=[str(pkgs)]):
        name = dist.metadata["Name"]
        version = dist.version
        licenses = [
            str(x) for x in dist.files or [] if "license" in str(x).lower() or "copying" in str(x).lower()
        ]
        if not any((pkgs / x).is_file() for x in licenses):
            raise ValueError(f"No notices for {name}")
        notices.append(f"{name} {version}   https://pypi.org/project/{name}/{version}/#files")
    (dest / "DEPENDENCIES.txt").write_text(
        "Python and Tcl/Tk notices are in LICENSE.txt, tcl and notices. Package notices are under packages in each distribution. Obtain the matching sources, including the unmodified certifi trust bundle, from these links.\n\n"
        + "\n".join(sorted(notices))
        + "\n",
        encoding="utf8",
    )
    wheel = ROOT / "dist" / f"klipper_fleet_mcp-{VERSION}-py3-none-any.whl"
    with ZipFile(wheel) as z:
        if any(x.startswith(("/", ".")) or ".." in Path(x).parts for x in z.namelist()):
            raise ValueError("Unexpected wheel member")
        z.extractall(dest)
    for f in ["THIRD_PARTY.md", "pyproject.toml"]:
        shutil.copyfile(ROOT / f, dest / f)
    subprocess.run(
        [
            dest / "python.exe",
            "-B",
            "-c",
            "import server,installer.gui,tkinter; from fleet.discovery import references; assert len(references('klipper.json'))>=210; print(tkinter.Tcl().eval('info patchlevel'))",
        ],
        cwd=dest,
        check=True,
    )


def main():
    if sys.platform != "win32" or sys.version_info[:2] != (3, 13) or sys.maxsize <= 2**32:
        raise SystemExit("Build on Windows x64 using the official full Python 3.13 with Tcl/Tk.")
    compiler = (
        shutil.which("iscc") or Path(os.environ["LOCALAPPDATA"]) / "Programs" / "Inno Setup 6" / "ISCC.exe"
    )
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "runtime"
        payload(dest)
        subprocess.run(
            [
                compiler,
                "/Qp",
                "/DVersion=" + VERSION,
                "/DPayload=" + str(dest),
                "/O" + str(ROOT / "dist"),
                ROOT / "installer" / "windows.iss",
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
