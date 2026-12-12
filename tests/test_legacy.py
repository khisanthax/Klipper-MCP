import json

import pytest

from fleet.files import digest
from installer.clients import custom, runtime
from installer.legacy import prepare
from installer.migrate import manifest
from installer.settings import NAME, apply


def sample(root):
    data = root / "local"
    (root / "fleet").mkdir(parents=True)
    (root / "fleet" / "files.py").write_text(
        "raise RuntimeError('never execute imported code')\n"
        "async def history(p):\n"
        "    dest=p.profile.get('history_host','archive')\n"
        "    return 'cd ~/config-git && git log --format=short'\n"
    )
    raw = json.dumps(
        {
            "archive": {"url": "http://archive.invalid", "ssh": "store"},
            "bench": {"url": "http://fixture.invalid", "history": "unit", "extra": [1, 2]},
        }
    ).encode()
    blob = b"fixture"
    path = data / "backups" / "bench" / "20261212T012345123456Z"
    path.mkdir(parents=True)
    (path / "index.json").write_text(json.dumps({"entry.cfg": digest(blob)}))
    (path / digest(blob)).write_bytes(blob)
    (data / "printers.json").write_bytes(raw)
    return data, path / digest(blob)


def test_copy_defaults_and_binding(tmp_path):
    root = tmp_path / "original"
    dest = tmp_path / "staged"
    data, _ = sample(root)
    before = manifest(data)
    counts = prepare(root, dest)
    assert counts["history_fields_added"] == 2 and counts["indexed_blobs"] == 1
    rows = json.loads((dest / "printers.json").read_bytes())
    assert rows["bench"]["history_host"] == "archive"
    assert rows["bench"]["history_repo"] == "~/config-git"
    assert rows["bench"]["extra"] == [1, 2]
    assert (dest / "printers.before-migration.json").read_bytes() == (data / "printers.json").read_bytes()
    assert manifest(data) == before
    c = custom(tmp_path / "client.json")
    apply(c, runtime(dest / "printers.json"), "register", tmp_path / "bak")
    assert json.loads(c.path.read_bytes())["mcpServers"][NAME]["env"]["KLIPPER_DATA"] == str(dest.resolve())
    with pytest.raises(ValueError):
        prepare(root, dest)


def test_no_promotion_after_corruption(tmp_path):
    root = tmp_path / "private"
    data, blob = sample(root)
    with pytest.raises(ValueError):
        prepare(root, data / "bad")
    blob.write_bytes(b"corrupt")
    with pytest.raises(ValueError):
        prepare(root, tmp_path / "dest")
    assert not (tmp_path / "dest").exists()
