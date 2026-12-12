"""Nonblocking, crash-released per-user locks shared by independent processes."""

import hashlib
import os
from contextlib import contextmanager
from pathlib import Path


class Failure(RuntimeError):
    pass


class Busy(Failure):
    pass


@contextmanager
def lease(key):
    folder = Path.home() / ".klipper-mcp" / "locks"
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = folder / hashlib.sha256(key.encode()).hexdigest()
    # Never unlink an active lock file. A contender must use the same inode.
    with path.open("a+b") as stream:
        try:
            if os.name == "nt":
                import msvcrt

                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise Busy("Write in progress or lock unavailable. Refresh before trying again.") from exc
        yield


def settings_lock(path):
    return lease("settings:" + os.path.normcase(str(path.expanduser().resolve())))
