"""Exclusive locks on permanent lock files.

A lock file is created once and never deleted, so no process can delete a file another process is
waiting on. The lock is held on byte 0 and released by the operating system when the process exits,
however it exits.
"""

import os
import time
from contextlib import contextmanager

if os.name == "nt":
    import msvcrt

    def _try_lock(fd):
        try:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False

    def _unlock(fd):
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

else:
    import fcntl

    def _try_lock(fd):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False

    def _unlock(fd):
        fcntl.flock(fd, fcntl.LOCK_UN)


class LockTimeout(OSError):
    """Another process held the lock for longer than the wait limit."""


@contextmanager
def hold(path, timeout=30.0):
    """Hold the exclusive lock on path, creating the lock file if it does not exist."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        deadline = time.monotonic() + timeout
        delay = 0.005
        while True:
            os.lseek(fd, 0, os.SEEK_SET)
            if _try_lock(fd):
                break
            if time.monotonic() >= deadline:
                raise LockTimeout(f"{path} is locked by another process")
            time.sleep(delay)
            delay = min(delay * 2, 0.1)
        try:
            yield
        finally:
            _unlock(fd)
    finally:
        os.close(fd)
