"""Importer tests using synthetic files, no recovered assets or graphical session."""

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "make_pong_import",
    Path(__file__).resolve().parents[1] / "scripts/import-make-pong.py",
)
IMPORTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IMPORTER)


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.repo = base / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / ".gitignore").write_text(".local/\n")
        IMPORTER.ROOT = self.repo
        IMPORTER.CAPTURED = self.repo / "apps/make-pong/port/captured"
        IMPORTER.RUNTIME = self.repo / ".local/make-pong-runtime"
        self.source = base / "port"
        self.rootfs = base / "rootfs"
        self.rootfs.mkdir()
        for directory in IMPORTER.REQUIRED_DIRS:
            (self.source / directory).mkdir(parents=True)
        for name in IMPORTER.GLUE:
            (self.source / name).write_text("# Test stub\n")
        self.relative = "make-pong/pong/index.html"
        self.write(self.source / self.relative, "ported\n")
        self.write(self.rootfs / "usr/share" / self.relative, "original\n")
        self.write(self.source / "make-pong/pong/other.js", "local only\n")
        self.write(self.source / "user-content/game.py", "# Private project\n")
        self.write(self.source / "sunquest_backend.py.pre-audio", "# Backup\n")

    @staticmethod
    def write(path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def test_capture_and_refuse_overwrite(self):
        IMPORTER.capture(self.source, self.rootfs)
        manifest = json.loads((IMPORTER.CAPTURED / "manifest.json").read_text())
        self.assertEqual(manifest["patches"][0]["path"], self.relative)
        self.assertIn("make-pong/pong/other.js", manifest["local_only_modified_files"])
        self.assertTrue((IMPORTER.RUNTIME / "user-content/game.py").is_file())
        self.assertFalse((IMPORTER.CAPTURED / "user-content").exists())
        self.assertFalse((IMPORTER.RUNTIME / "sunquest_backend.py.pre-audio").exists())
        self.assertEqual((self.source / self.relative).read_text(), "ported\n")
        with self.assertRaisesRegex(RuntimeError, "already exists"):
            IMPORTER.capture(self.source, self.rootfs)

    def test_run_restores_original_and_rejects_unexpected_changes(self):
        IMPORTER.capture(self.source, self.rootfs)
        target = IMPORTER.RUNTIME / self.relative
        target.write_text("original\n")
        self.assertEqual(IMPORTER.run(), 0)
        self.assertEqual(target.read_text(), "ported\n")
        target.write_text("unexpected work\n")
        with self.assertRaisesRegex(RuntimeError, "Unexpected local modification"):
            IMPORTER.run()
        self.assertEqual(target.read_text(), "unexpected work\n")


if __name__ == "__main__":
    unittest.main()
