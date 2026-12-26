#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Regression tests for Make Light, Midori removal, native educational apps, and graphical env fixes."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core import apps as core_apps
from sunquestos_core import modules as core_modules
from sunquestos_core.environment import graphical_environment


class TestAppRegistryAndEnvironment(unittest.TestCase):
    def test_midori_is_removed_from_registry_and_dashboard_catalog(self):
        self.assertNotIn("midori", core_apps.NATIVE_APPS)
        self.assertIsNone(core_apps.resolve("midori", [], root=ROOT))
        self.assertFalse((ROOT / "desktop/dashboard/share/kano-app-catalog/midori.app").exists())

        glue_dir = str(ROOT / "desktop/dashboard/port/captured/glue")
        sys.path.insert(0, glue_dir)
        try:
            import backend.apps as dash_apps
            self.assertIn("midori", dash_apps.TEMPORARILY_DISABLED_APPS)
            self.assertIn("powerup", dash_apps.TEMPORARILY_DISABLED_APPS)
        finally:
            sys.path.remove(glue_dir)

    def test_vscode_and_python_ide_registered(self):
        self.assertTrue((ROOT / "desktop/dashboard/share/kano-app-catalog/vscode.app").is_file())
        self.assertTrue((ROOT / "desktop/dashboard/share/kano-app-catalog/python-ide.app").is_file())
        self.assertIn("vscode", core_apps.NATIVE_APPS)
        self.assertIn("python-ide", core_apps.NATIVE_APPS)
        self.assertEqual(core_apps.normalize("code", []), "vscode")
        self.assertEqual(core_apps.normalize("thonny", []), "python-ide")
        py_res = core_apps.resolve("python-ide", [], root=ROOT)
        self.assertIsNotNone(py_res)
        self.assertTrue(py_res[0][0].endswith(("thonny", "idle3", "idle")))

    def test_make_light_and_native_apps_resolve(self):
        for cmd in ("powerup", "make-light"):
            resolved = core_apps.resolve(cmd, [], root=ROOT)
            self.assertIsNotNone(resolved, cmd)
            argv, cwd = resolved
            self.assertEqual(cwd, ROOT)
            self.assertTrue(argv[1].endswith("scripts/run-make-light.py"))

        for slug in ("numpty-physics", "make-music", "openttd", "painter", "tux-paint", "tux-typing"):
            resolved = core_apps.resolve(slug, [], root=ROOT)
            self.assertIsNotNone(resolved, f"Expected {slug} to resolve on installed system")

        tuxtype_cmd, _ = core_apps.resolve("tux-typing", [], root=ROOT)
        self.assertIn("-w", tuxtype_cmd)

        tuxpaint_cmd, _ = core_apps.resolve("tux-paint", [], root=ROOT)
        self.assertIn("--windowed", tuxpaint_cmd)

        lo_cmd, _ = core_apps.resolve("libreoffice", [], root=ROOT)
        self.assertIn("--nologo", lo_cmd)

        scratch_res = core_apps.resolve("scratch", [], root=ROOT)
        if scratch_res is not None:
            scratch_cmd, _ = scratch_res
            self.assertNotIn("--ozone-platform=wayland", scratch_cmd)

    def test_graphical_environment_suppresses_vulkan_warnings_and_preserves_sdl12(self):
        env = graphical_environment(ROOT, {"PATH": "/usr/bin:/bin"})
        self.assertIn("/usr/games", env["PATH"].split(os.pathsep))
        self.assertEqual(env["GSK_RENDERER"], "ngl")
        self.assertEqual(env["GDK_DISABLE"], "vulkan")
        self.assertIn("--disable-vulkan", env["QTWEBENGINE_CHROMIUM_FLAGS"])
        self.assertNotIn("SDL_VIDEODRIVER", env)

    def test_make_light_module_manifest_valid(self):
        found = {m["id"]: m for m in core_modules.discover_modules(root=ROOT)}
        self.assertIn("make-light", found)
        self.assertNotEqual(found["make-light"]["status"], "invalid")
        self.assertTrue(found["make-light"]["installed"])


class TestMakeLightIsolatedSimulatorAndPersistence(unittest.TestCase):
    def test_challenges_simulator_gif_and_isolated_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env["HOME"] = tmp
            env["MAKE_LIGHT_TEMP_DIR"] = os.path.join(tmp, "rt")
            py_paths = [
                str(ROOT / "apps/make-light"),
                str(ROOT / "compatibility/learner"),
                str(ROOT / "src"),
                str(ROOT / "core/profiles"),
                str(ROOT / "core/toolset"),
            ]
            env["PYTHONPATH"] = os.pathsep.join(py_paths)

            check_code = """
import json, os, subprocess, sys
from make_light.logic import Challenges, CodeCache
from make_light.boards.available_boards import AVAILABLE_BOARDS
from make_light.paths import SAVE_DIR, GIF_DIR, GIF_FILE_NAME

assert SAVE_DIR.startswith(os.environ["HOME"]), SAVE_DIR

ch = Challenges.get_instance()
ch.device = "Lightboard"
assert len(ch.groups) == 1 and len(ch.groups[0]) == 11
ch.device = "LED Speaker"
assert len(ch.groups) == 1 and len(ch.groups[0]) == 7

sb = AVAILABLE_BOARDS["Lightboard"]["simulation_board"]()
code_path = os.path.join(os.environ["MAKE_LIGHT_TEMP_DIR"], "powerup-code-all.py")
user_code = 'board.on(A1)\\nboard.rectangle((1, 1), (4, 4))\\n'
with open(code_path, "w", encoding="utf-8") as fh:
    fh.write(sb.preamble + "\\n" + user_code + sb.postamble)

worker_env = os.environ.copy()
worker_env["POWERUP_TEST"] = "1"
worker_env["BOARD"] = "Lightboard"
proc = subprocess.Popen(
    [sys.executable, os.path.join(os.path.dirname(sb.BOARD_DIR), "..", "router", "runners", "animation_plug.py")],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    text=True, bufsize=1, env=worker_env,
)
assert proc.stdout.readline().strip() == "LOADING-COMPLETE"
proc.stdin.write("START-ANIMATION\\n")
proc.stdin.flush()
frames = 0
while True:
    line = proc.stdout.readline().strip()
    if line.startswith("FRAME "):
        frames += 1
    elif line == "ANIMATION-FINISHED":
        break
    else:
        raise AssertionError(f"Unexpected worker output: {line}")
assert frames >= 2, frames

proc.stdin.write("SAVE-ANIMATION\\n")
proc.stdin.flush()
assert proc.stdout.readline().strip() == "ANIMATION-SAVED"
proc.stdin.write("QUIT-ANIMATION\\n")
proc.stdin.flush()
proc.wait(timeout=5)
assert os.path.isfile(os.path.join(GIF_DIR, GIF_FILE_NAME))

cache = CodeCache.get()
err = cache.save(user_code, {"title": "TestBlink", "description": "Unit test", "hwRef": {"code": "Lightboard"}})
assert err is None, err
saved_file = os.path.join(SAVE_DIR, "TestBlink.lightcode")
assert os.path.isfile(saved_file)
loaded_code, loaded_board = cache.load(saved_file)
assert loaded_board == "Lightboard"
assert "board.on(A1)" in loaded_code
"""
            res = subprocess.run(
                [sys.executable, "-c", check_code],
                env=env,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)


if __name__ == "__main__":
    unittest.main()
