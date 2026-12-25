#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Sprint 3 (M2) fault-injection, backup/restore, progression, projects, and event-queue tests."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core.profiles import ProfileStore, SCHEMA_VERSION, MAX_EVENT_QUEUE
from sunquestos_core import progression


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSprint3FaultInjection(unittest.TestCase):
    def test_corrupt_json_rejected_and_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            state_path = store.root / "apps" / "pong" / "state.json"
            state_path.parent.mkdir(parents=True)
            state_path.write_text("{corrupt json", encoding="utf-8")

            with self.assertRaises(json.JSONDecodeError):
                store.read_app("pong")
            self.assertEqual(state_path.read_text(encoding="utf-8"), "{corrupt json")

    def test_non_object_json_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            state_path = store.root / "apps" / "pong" / "state.json"
            state_path.parent.mkdir(parents=True)
            state_path.write_text("[1, 2, 3]", encoding="utf-8")

            with self.assertRaises(ValueError):
                store.read_app("pong")

    def test_interrupted_replace_preserves_original_and_cleans_temp(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            store.initialize(username="learner")
            profile_path = store.root / "profile" / "profile.json"
            before = profile_path.read_text(encoding="utf-8")

            with patch("sunquestos_core.profiles.os.replace", side_effect=OSError(28, "No space left on device")):
                with self.assertRaises(OSError):
                    store.set_identity("learner", "Updated Name")

            self.assertEqual(profile_path.read_text(encoding="utf-8"), before)
            leftovers = [p for p in profile_path.parent.iterdir() if p.name.startswith(".sunquestos-profile-")]
            self.assertEqual(leftovers, [])

    def test_cross_process_flock_increments_without_loss(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / ".kanoprofile"
            worker = (
                "import sys; sys.path.insert(0, sys.argv[1]); "
                "from sunquestos_core.profiles import ProfileStore; "
                "s = ProfileStore(sys.argv[2]); "
                "[s.increment_app_variable('counter', 'hits', 1) for _ in range(25)]"
            )
            p1 = subprocess.Popen([sys.executable, "-c", worker, str(ROOT / "src"), str(root)])
            p2 = subprocess.Popen([sys.executable, "-c", worker, str(ROOT / "src"), str(root)])
            self.assertEqual(p1.wait(timeout=15), 0)
            self.assertEqual(p2.wait(timeout=15), 0)
            self.assertEqual(ProfileStore(root).get("counter", "hits"), 50)


class TestSprint3BackupAndEvents(unittest.TestCase):
    def test_backup_export_and_non_destructive_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src_store = ProfileStore(tmp_path / "src")
            src_store.initialize(username="alice")
            src_store.set_app_variable("make-pong", "level", 4)
            src_store.set_app_variable("make-pong", "custom_meta", {"keep": True})
            backup_file = tmp_path / "backup.json"
            snap = src_store.export_backup(backup_file)
            self.assertEqual(snap["schema_version"], SCHEMA_VERSION)

            dst_store = ProfileStore(tmp_path / "dst")
            dst_store.set_app_variable("make-pong", "level", 9)
            dst_store.import_backup(backup_file, overwrite=False)
            # Existing higher field is preserved on non-destructive merge
            self.assertEqual(dst_store.get("make-pong", "level"), 9)
            self.assertEqual(dst_store.get("make-pong", "custom_meta"), {"keep": True})

    def test_backup_rejects_invalid_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bad = tmp_path / "bad.json"
            bad.write_text('{"format": "wrong"}', encoding="utf-8")
            store = ProfileStore(tmp_path / "store")
            with self.assertRaises(ValueError):
                store.import_backup(bad)

    def test_achievement_event_queue_bounded_and_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            with patch("socket.socket", side_effect=AssertionError("Network access")):
                store.record_achievement_event("badge_earned", "make-pong", {"level": 1})
                store.record_achievement_event("quest_done", "story-mode", "beach")
                events = store.list_achievement_events()
            self.assertEqual(len(events), 2)
            self.assertEqual(events[0]["event_type"], "badge_earned")
            self.assertEqual(events[1]["app"], "story-mode")
            self.assertLessEqual(len(events), MAX_EVENT_QUEUE)


class TestSprint3Progression(unittest.TestCase):
    def test_empty_profile_is_level_1_zero_xp(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            info = progression.summary(store)
            self.assertEqual(info["xp"], 0)
            self.assertEqual(info["level"], 1)
            self.assertEqual(info["next_level_xp"], 150)
            self.assertEqual(info["progress"], 0.0)

    def test_level_boundaries_match_original_rules(self):
        self.assertEqual(progression.calculate_level(0)[0], 1)
        self.assertEqual(progression.calculate_level(149)[0], 1)
        self.assertEqual(progression.calculate_level(150)[0], 2)
        self.assertEqual(progression.calculate_level(300)[0], 3)
        self.assertEqual(progression.calculate_level(3000)[0], 9)
        self.assertEqual(progression.calculate_level(9999)[3], 1.0)

    def test_make_pong_xp_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProfileStore(Path(tmp) / ".kanoprofile")
            store.advance_make_pong(4)  # 5 + 5 + 7 + 7 = 24
            self.assertEqual(progression.calculate_xp(store), 24)
            store.advance_make_pong(2)  # must not decrease
            self.assertEqual(progression.calculate_xp(store), 24)


class TestSprint3RenameAndProjects(unittest.TestCase):
    def test_rename_learner_rollback_plan(self):
        mod = _load_module("rename_learner", "scripts/rename-learner.py")
        steps = mod.rollback_plan("olduser", "newuser")
        self.assertTrue(any("usermod" in " ".join(s) for s in steps))

    def test_projects_safe_path_export_and_delete(self):
        sys.path[:0] = [
            str(ROOT / "compatibility/learner"),
            str(ROOT / "core/profiles"),
            str(ROOT / "core/toolset"),
        ]
        from kano_i18n.init import install
        install("kano-profile")
        import kano_profile_gui.projects as projects

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            data_dir = tmp_path / "projects"
            export_dir = tmp_path / "export"
            outside = tmp_path / "outside.txt"
            data_dir.mkdir()
            outside.write_text("do not touch", encoding="utf-8")
            (data_dir / "game.draw").write_text("ok", encoding="utf-8")
            (data_dir / "link.draw").symlink_to(outside)

            with self.assertRaises(ValueError):
                projects.resolve_project_path(data_dir, "../outside.txt")
            with self.assertRaises(ValueError):
                projects.resolve_project_path(data_dir, "link.draw")

            dest = projects.export_project(data_dir, "game.draw", export_dir)
            self.assertEqual(dest.read_text(encoding="utf-8"), "ok")
            self.assertTrue(projects.delete_project(data_dir, "game.draw"))
            self.assertFalse((data_dir / "game.draw").exists())


if __name__ == "__main__":
    unittest.main()
