# SPDX-License-Identifier: GPL-2.0-only
"""Tests for the local profile service (all files in private temporary homes)."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from sunquestos_core.environment import app_environment
from sunquestos_core.profiles import ProfileStore


class ProfileTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.root = self.home / ".kanoprofile"
        self.store = ProfileStore(self.root)

    def seed(self, relative, value):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def cli(self, *args):
        env = dict(os.environ, HOME=str(self.home))
        return subprocess.run(
            [sys.executable, str(REPO / "compatibility/bin/kano-profile-cli"), *args],
            capture_output=True, text=True, env=env,
        )

    def test_initial_identity_preserves_fields(self):
        self.seed("profile/profile.json", {"username_linux": "learner", "avatar": "old"})
        self.assertEqual(self.store.initialize("new"),
                         {"username_linux": "learner", "avatar": "old",
                          "kanoworld_username": None})
        self.assertEqual(self.store.local_username(), "learner")
        self.assertEqual(self.cli("is_registered").stdout.strip(), "0")

    def test_make_pong_preserves_progress_and_unknown_fields(self):
        self.seed("apps/make-pong/state.json",
                  {"level": 8, "shared": 0, "blocks_created": 43, "extra": {"x": 1}})
        self.assertEqual(self.store.advance_make_pong(3), (8, 8))
        self.assertEqual(self.store.advance_make_pong(9), (8, 9))
        state = self.store.update_make_pong_stats("2", "1", "5")
        self.assertEqual((state["level"], state["blocks_created"], state["clicked_make"]),
                         (9, 45, 1))
        self.assertEqual(state["extra"], {"x": 1})
        self.assertEqual(self.cli("levels", "make-pong").stdout.strip(), "9,0")
        with self.assertRaises(ValueError):
            self.store.advance_make_pong(17)

    def test_minigame_scores_and_cli(self):
        result = self.cli("save_app_state_variable", "love-minigames", "pong_result", "3,2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.cli("load_app_state_variable", "love-minigames",
                                  "pong_result").stdout.strip(), "3,2")
        self.store.save_minigame("flappy_judoka_best_score", "14")
        self.store.save_minigame("flappy_judoka_best_score", "3")
        self.assertEqual(self.store.get("love-minigames", "flappy_judoka_best_score"), 14)
        with self.assertRaises(ValueError):
            self.store.save_minigame("pong_result", "3,3")
        self.assertEqual(self.cli("load_app_state_variable", "love-minigames",
                                  "unknown").stdout.strip(), "VARIABLE_NOT_FOUND")
        self.assertNotEqual(self.cli("save_app_state_variable", "make-pong",
                                     "level", "16").returncode, 0)

    def test_corrupt_file_not_overwritten(self):
        path = self.seed("apps/make-pong/state.json", {})
        path.write_text("{broken")
        with self.assertRaises(ValueError):
            self.store.update_make_pong_stats(1, 1, 1)
        self.assertEqual(path.read_text(), "{broken")

    def test_concurrent_statistics_not_lost(self):
        with ThreadPoolExecutor(max_workers=8) as worker:
            list(worker.map(lambda _: ProfileStore(self.root).update_make_pong_stats(1, 1, 2),
                            range(60)))
        state = self.store.read_app("make-pong")
        self.assertEqual((state["blocks_created"], state["clicked_make"], state["lines_of_code"]),
                         (60, 60, 120))

    def test_validation_and_environment(self):
        with self.assertRaises(ValueError):
            self.store.read_app("../other")
        with self.assertRaises(ValueError):
            self.store.update_make_pong_stats(-1, 1, 2)
        self.assertFalse((self.root / "apps/make-pong/state.json").exists())
        env = app_environment(REPO, {"PYTHONPATH": "/other"})
        self.assertEqual(env["SUNQUESTOS_COMPAT_ROOT"], str(REPO / "compatibility"))
        self.assertEqual(env["PYTHONPATH"], f"{REPO / 'src'}{os.pathsep}/other")
        self.assertNotIn("SUNQUESTOS_LAUNCH_REQUEST", env)


if __name__ == "__main__":
    unittest.main()
