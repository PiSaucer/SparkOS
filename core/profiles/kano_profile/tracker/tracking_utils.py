#
# tracking_utils.py
#
# Copyright (C) 2014 - 2017 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Utility functions useful for tracking
#

import fcntl
import os
import time


class open_locked(object):
    """A Python 3 compatible file wrapper acquiring an exclusive flock."""

    def __init__(self, path, mode='r', *args, **kwargs):
        if 'b' not in mode and 'encoding' not in kwargs:
            kwargs['encoding'] = 'utf-8'
        parent = os.path.dirname(os.path.abspath(path))
        if parent:
            os.makedirs(parent, exist_ok=True)
        self._fh = open(path, mode, *args, **kwargs)
        try:
            fcntl.flock(self._fh.fileno(), fcntl.LOCK_EX)
        except Exception:
            self._fh.close()
            raise

    def __enter__(self):
        return self._fh

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def __iter__(self):
        return iter(self._fh)

    def __getattr__(self, name):
        return getattr(self._fh, name)

    def close(self):
        if self._fh and not self._fh.closed:
            try:
                fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            self._fh.close()


def is_pid_running(pid):
    """Return True if a process with the given PID exists."""
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def get_nearest_previous_monday():
    """Return the timestamp of the nearest past Monday."""
    t = time.time()
    day = 24 * 60 * 60
    week = 7 * day

    r = (t - (t % week)) - (3 * day)
    if (t - r) >= week:
        r += week

    return int(r)


def get_utc_offset():
    """Return the local UTC offset in seconds."""
    is_dst = time.daylight and time.localtime().tm_isdst > 0
    return -int(time.altzone if is_dst else time.timezone)
