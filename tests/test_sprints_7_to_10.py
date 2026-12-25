#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Regression tests for Sprint 7–10 foundations: modules, packaging, image skeleton, updates, and security."""

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core import modules as core_modules
from sunquestos_core import updates as core_updates


class TestSprint7ModulesAndPackaging(unittest.TestCase):
    def test_all_module_manifests_discover_and_validate(self):
        found = core_modules.discover_modules(root=ROOT)
        ids = {m["id"] for m in found}
        for expected in ("story-mode", "pong", "flappy-judoka", "make-pong", "make-snake", "terminal-quest"):
            self.assertIn(expected, ids)
        for mod in found:
            with self.subTest(module=mod["id"]):
                self.assertNotEqual(mod["status"], "invalid", mod.get("error"))
                self.assertTrue(mod["installed"])

    def test_module_enable_disable_persists_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "modules.json"
            core_modules.set_module_enabled("pong", False, config_path=cfg)
            found = {m["id"]: m for m in core_modules.discover_modules(root=ROOT, config_path=cfg)}
            self.assertFalse(found["pong"]["enabled"])
            self.assertTrue(found["story-mode"]["enabled"])

    def test_debian_packaging_files_exist(self):
        for name in ("control", "changelog", "rules", "install"):
            self.assertTrue((ROOT / "packaging/debian" / name).is_file())


class TestSprint8ImageSkeleton(unittest.TestCase):
    def test_pi_gen_skeleton_present(self):
        self.assertTrue((ROOT / "image/pi-gen/README.md").is_file())
        pkgs = (ROOT / "image/pi-gen/stage-sunquestos/00-install-packages/00-packages").read_text(encoding="utf-8")
        self.assertIn("python3-pyqt5", pkgs)
        self.assertIn("love", pkgs)


class TestSprint9OfflineUpdateBundle(unittest.TestCase):
    def _make_bundle(self, directory: Path, arch="arm64", payload=b"fake-deb-bytes", override_hash=None):
        pkg = directory / "sunquestos_1.0.0_arm64.deb"
        pkg.write_bytes(payload)
        digest = override_hash or hashlib.sha256(payload).hexdigest()
        manifest = {
            "schema_version": 1,
            "version": "1.0.0",
            "architecture": arch,
            "packages": [{
                "filename": pkg.name,
                "sha256": digest,
                "size": len(payload),
            }],
        }
        (directory / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    def test_valid_bundle_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self._make_bundle(base)
            data = core_updates.verify_offline_bundle(base)
            self.assertEqual(data["version"], "1.0.0")

    def test_wrong_arch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self._make_bundle(base, arch="amd64")
            with self.assertRaises(ValueError):
                core_updates.verify_offline_bundle(base, expected_arch="arm64")

    def test_bad_hash_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self._make_bundle(base, override_hash="0" * 64)
            with self.assertRaises(ValueError):
                core_updates.verify_offline_bundle(base)

    def test_security_and_contributing_docs_exist(self):
        for rel in ("docs/threat-model.md", "docs/updates-and-recovery.md", "SECURITY.md", "CONTRIBUTING.md"):
            self.assertTrue((ROOT / rel).is_file())


if __name__ == "__main__":
    unittest.main()
