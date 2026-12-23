# SPDX-License-Identifier: GPL-2.0-only
"""Isolated tests for Terminal Quest ProfileStore integration."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TerminalQuestProfileTests(unittest.TestCase):
    def _run_tq_python(self, home, code):
        env = os.environ.copy()
        env["HOME"] = str(home)
        env["PYTHONPATH"] = str(ROOT / "apps" / "terminal-quest")
        result = subprocess.run(
            [sys.executable, "-c", code],
            env=env,
            cwd=str(ROOT / "apps" / "terminal-quest"),
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr or result.stdout)
        return result.stdout

    def test_profile_paths_respect_home_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            out = self._run_tq_python(
                home,
                "from kano_profile import paths; print(paths.kanoprofile_dir)",
            )
            self.assertEqual(out.strip(), str(home / ".kanoprofile"))

    def test_save_load_increment_and_preserve_unknown_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            state_path = home / ".kanoprofile" / "apps" / "linux-story" / "state.json"
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(
                json.dumps({"level": 2, "custom_meta": {"keep": True}}),
                encoding="utf-8",
            )
            self._run_tq_python(
                home,
                """
from kano_profile.apps import (
    load_app_state,
    load_app_state_variable,
    save_app_state_variable,
    increment_app_state_variable,
    update_upwards,
)
assert load_app_state_variable("linux-story", "level") == 2
save_app_state_variable("linux-story", "level", 3)
increment_app_state_variable("linux-story", "steps", 4)
update_upwards("linux-story", "level", 1)
assert load_app_state_variable("linux-story", "level") == 3
update_upwards("linux-story", "level", 5)
assert load_app_state_variable("linux-story", "level") == 5
data = load_app_state("linux-story")
assert data["custom_meta"] == {"keep": True}
assert data["steps"] == 4
""",
            )
            lock_path = state_path.with_name(state_path.name + ".lock")
            self.assertTrue(lock_path.exists())
            saved = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["level"], 5)
            self.assertEqual(saved["steps"], 4)
            self.assertEqual(saved["custom_meta"], {"keep": True})
            self.assertIn("save_date", saved)

    def test_malformed_json_rejected_not_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            state_path = home / ".kanoprofile" / "apps" / "linux-story" / "state.json"
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text("{broken", encoding="utf-8")
            env = os.environ.copy()
            env["HOME"] = str(home)
            env["PYTHONPATH"] = str(ROOT / "apps" / "terminal-quest")
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    'from kano_profile.apps import save_app_state_variable; '
                    'save_app_state_variable("linux-story", "level", 1)',
                ],
                env=env,
                cwd=str(ROOT / "apps" / "terminal-quest"),
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(state_path.read_text(encoding="utf-8"), "{broken")


if __name__ == "__main__":
    unittest.main()
