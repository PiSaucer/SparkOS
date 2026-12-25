#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Regression tests for Sprint 2 (M1): patch replay, importers, unified app registry, CLI, and learner compat."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "compatibility" / "learner"))

from sunquestos_core import apps as core_apps
import kano_i18n.init as i18n
from kano_content.extended_paths import MultiPathSearch


def _load_script(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSprint2DashboardPatchManifest(unittest.TestCase):
    def test_all_tracked_patches_are_valid_unified_diffs(self):
        captured = ROOT / "desktop/dashboard/port/captured"
        manifest = json.loads((captured / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["patches"]), 13)
        for entry in manifest["patches"]:
            patch_path = captured / entry["patch"]
            with self.subTest(patch=entry["patch"]):
                self.assertTrue(patch_path.is_file())
                text = patch_path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("--- "))
                self.assertIn("\n+++ ", text)
                self.assertEqual(len(entry["original_sha256"]), 64)
                self.assertEqual(len(entry["ported_sha256"]), 64)

    def test_dashboard_checked_rejects_traversal_and_symlinks(self):
        importer = _load_script("import_dashboard", "scripts/import-dashboard.py")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "root"
            outside = Path(tmp) / "outside.txt"
            base.mkdir()
            outside.write_text("secret", encoding="utf-8")
            (base / "link.txt").symlink_to(outside)

            with self.assertRaises(ValueError):
                importer.checked(base, "../outside.txt")
            with self.assertRaises(ValueError):
                importer.checked(base, "/etc/passwd")
            with self.assertRaises(ValueError):
                importer.checked(base, "link.txt")


class TestSprint2MakePongImporter(unittest.TestCase):
    def test_checked_rejects_traversal_and_symlink_escape(self):
        importer = _load_script("import_make_pong", "scripts/import-make-pong.py")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "root"
            outside = Path(tmp) / "outside.txt"
            base.mkdir()
            outside.write_text("x", encoding="utf-8")
            (base / "escape").symlink_to(outside)

            with self.assertRaises(ValueError):
                importer.checked(base, "../outside.txt")
            with self.assertRaises(ValueError):
                importer.checked(base, "escape")

    def test_make_pong_prepare_replays_patch_atomically(self):
        importer = _load_script("import_make_pong_prep", "scripts/import-make-pong.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / "baseline"
            captured = tmp_path / "captured"
            runtime = tmp_path / "runtime"
            (source / "make-pong/pong").mkdir(parents=True)
            (source / "kano-blocks").mkdir()
            (source / "kano-toolset").mkdir()
            orig = source / "make-pong/pong/index.html"
            orig.write_text("<html>old</html>\n", encoding="utf-8")

            ported_file = tmp_path / "index.html"
            ported_file.write_text("<html>new</html>\n", encoding="utf-8")
            diff = subprocess.run(
                ["diff", "-u", "--label", "a/make-pong/pong/index.html",
                 "--label", "b/make-pong/pong/index.html", str(orig), str(ported_file)],
                capture_output=True, check=False
            )
            self.assertEqual(diff.returncode, 1)
            (captured / "patches/make-pong/pong").mkdir(parents=True)
            (captured / "patches/make-pong/pong/index.html.patch").write_bytes(diff.stdout)
            for name in importer.GLUE:
                (captured / name).write_text("x = 1\n", encoding="utf-8")
            manifest = {
                "glue": list(importer.GLUE),
                "patches": [{
                    "path": "make-pong/pong/index.html",
                    "patch": "patches/make-pong/pong/index.html.patch",
                    "original_sha256": importer.sha256(orig),
                    "ported_sha256": importer.sha256(ported_file),
                }],
            }
            (captured / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            runtime.mkdir()
            (runtime / "make-pong/pong").mkdir(parents=True)
            (runtime / "make-pong/pong/index.html").write_text("<html>old</html>\n", encoding="utf-8")
            importer.apply_patches_and_glue(runtime, captured)
            self.assertEqual(
                (runtime / "make-pong/pong/index.html").read_text(encoding="utf-8"),
                "<html>new</html>\n",
            )


class TestSprint2UnifiedAppRegistry(unittest.TestCase):
    def test_aliases_and_power_actions(self):
        self.assertEqual(core_apps.normalize("kanoOverworld", []), "story-mode")
        self.assertEqual(core_apps.normalize("sudo shutdown -h now", []), "shutdown")
        self.assertEqual(core_apps.normalize("shutdown", []), "shutdown")
        self.assertIn("not enabled", core_apps.unavailable_message("reboot").lower())

    def test_adventure_unavailable_message_without_duplicate_branch(self):
        self.assertIn("bsdgames", core_apps.unavailable_message("adventure"))

    def test_terminal_quest_uses_root_without_hardcoded_home(self):
        argv, cwd = core_apps.resolve("terminal-quest", [], root=Path("/tmp/fake-sq"))
        self.assertEqual(cwd, Path("/tmp/fake-sq/apps/terminal-quest"))
        self.assertTrue(argv[1].endswith("bin/linux-story-gui"))

    def test_dashboard_commands_delegates_to_core_apps(self):
        glue_dir = str(ROOT / "desktop/dashboard/port/captured/glue")
        sys.path.insert(0, glue_dir)
        try:
            import backend.commands as dash_commands
            self.assertIs(dash_commands.normalize, core_apps.normalize)
            self.assertIs(dash_commands.unavailable_message, core_apps.unavailable_message)
        finally:
            sys.path.remove(glue_dir)


class TestSprint2ProfileCliAndLearnerCompat(unittest.TestCase):
    def test_profile_cli_rejects_traversal_identifiers(self):
        cli = ROOT / "compatibility/bin/kano-profile-cli"
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env["HOME"] = tmp
            for bad_args in (
                ["show", "../etc/passwd"],
                ["levels", "foo/bar"],
                ["load_app_state_variable", "pong", ".."],
                ["game_profile", ""],
            ):
                with self.subTest(args=bad_args):
                    proc = subprocess.run(
                        [sys.executable, str(cli), *bad_args],
                        env=env, capture_output=True, text=True,
                    )
                    self.assertNotEqual(proc.returncode, 0)

    def test_i18n_missing_locale_dir_falls_back(self):
        tr = i18n.install("nonexistent-app", "/tmp/definitely-missing-locale-dir")
        self.assertEqual(tr.gettext("Hello World"), "Hello World")

    def test_multipath_missing_file_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            mps = MultiPathSearch.create(tmp)
            self.assertIsNone(mps.get_file("does-not-exist.txt"))
            self.assertIsNone(mps.get_dir("does-not-exist-dir"))


if __name__ == "__main__":
    unittest.main()
