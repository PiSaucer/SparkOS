#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Sprint 4 (M3) regression tests for Story Mode supervisor and minigame persistence."""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core.profiles import ProfileStore


def _load_supervisor():
    spec = importlib.util.spec_from_file_location("run_story_mode", ROOT / "scripts/run-story-mode.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSprint4StoryModeSupervisor(unittest.TestCase):
    def test_cli_check_passes(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts/run-story-mode.py"), "--check"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("PASS: Story Mode supervisor ready", proc.stdout)

    def test_clean_close_without_request_returns_zero(self):
        mod = _load_supervisor()
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"HOME": tmp}):
                def fake_run(cmd, cwd=None, env=None):
                    return SimpleNamespace(returncode=0)
                rc = mod.run_supervisor(runner=fake_run, max_iterations=5)
        self.assertEqual(rc, 0)

    def test_nonzero_story_exit_propagates_without_loop(self):
        mod = _load_supervisor()
        calls = []
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"HOME": tmp}):
                def fake_run(cmd, cwd=None, env=None):
                    calls.append(cmd)
                    return SimpleNamespace(returncode=2)
                rc = mod.run_supervisor(runner=fake_run, max_iterations=5)
        self.assertEqual(rc, 2)
        self.assertEqual(len(calls), 1)

    def test_unsupported_apps_hit_failure_limit_no_infinite_loop(self):
        mod = _load_supervisor()
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"HOME": tmp}):
                def fake_run(cmd, cwd=None, env=None):
                    req = Path(env["SUNQUESTOS_LAUNCH_REQUEST"])
                    req.write_text("make-minecraft", encoding="utf-8")
                    return SimpleNamespace(returncode=0)
                rc = mod.run_supervisor(runner=fake_run, max_failures=2, max_iterations=10)
        self.assertEqual(rc, 1)


class TestSprint4MinigameAndStoryRules(unittest.TestCase):
    def test_pong_requires_completed_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            self.assertEqual(store.save_minigame("pong_result", "3,1"), "3,1")
            with self.assertRaises(ValueError):
                store.save_minigame("pong_result", "2,2")
            with self.assertRaises(ValueError):
                store.save_minigame("pong_result", "3,3")

    def test_flappy_judoka_score_is_monotonic(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            self.assertEqual(store.save_minigame("flappy_judoka_best_score", "12"), 12)
            self.assertEqual(store.save_minigame("flappy_judoka_best_score", "5"), 12)
            self.assertEqual(store.save_minigame("flappy_judoka_best_score", "25"), 25)

    def test_story_discovery_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            store.save_story_progress(45)
            self.assertEqual(store.get("kano-overworld", "discovered"), 45)
            with self.assertRaises(ValueError):
                store.save_story_progress(101)


if __name__ == "__main__":
    unittest.main()
