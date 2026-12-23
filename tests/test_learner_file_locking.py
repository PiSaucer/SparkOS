#!/usr/bin/env python3

import errno
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path[:0] = [
    str(ROOT / "compatibility" / "learner"),
    str(ROOT / "core" / "toolset"),
    str(ROOT / "core" / "profiles"),
    str(ROOT / "src"),
]

from kano.utils.file_operations import (
    open_locked,
    TimeoutException,
)


class TestFileLocking(unittest.TestCase):

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.path = Path(self.directory.name) / "test.txt"
        self.path.write_text("SunQuestOS")

    def test_read(self):
        with open_locked(self.path, "r") as handle:
            self.assertEqual(handle.read(), "SunQuestOS")

    def test_write(self):
        with open_locked(self.path, "a") as handle:
            handle.write(" Learner")

        self.assertEqual(
            self.path.read_text(),
            "SunQuestOS Learner",
        )

    def test_release(self):
        with open_locked(self.path, "r"):
            pass

        with open_locked(
            self.path, "r", nonblock=True
        ) as handle:
            self.assertFalse(handle.closed)

    def test_nonblocking_contention(self):
        with open_locked(self.path, "r"):
            with self.assertRaises(OSError) as error:
                open_locked(
                    self.path, "r", nonblock=True
                )

            self.assertIn(
                error.exception.errno,
                (errno.EAGAIN, errno.EACCES),
            )

    def test_timeout(self):
        with open_locked(self.path, "r"):
            with self.assertRaises(TimeoutException):
                open_locked(
                    self.path, "r", timeout=0.05
                )


if __name__ == "__main__":
    unittest.main()
