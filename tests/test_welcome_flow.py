"""Unit tests for the recovered offline Kano welcome application."""
import importlib.util
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "scripts" / "run-welcome.py"


def _load_run_welcome():
    spec = importlib.util.spec_from_file_location("run_welcome", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeWindow:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


class FakeStage:
    def __init__(self, stage_id, log):
        self.id = stage_id
        self._log = log

    def __call__(self, ctl):
        self._ctl = ctl
        return self

    def first_scene(self):
        self._log.append((self.id, "first"))

    def second_scene(self):
        self._log.append((self.id, "second"))


class WelcomeFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load_run_welcome()

    def test_stages_import_cleanly_without_tracker(self):
        import gi
        gi.require_version("Gtk", "3.0")
        stage_classes = self.mod._load_stage_classes(intro_only=False)
        self.assertEqual([c.id for c in stage_classes], list(self.mod.STAGE_IDS))
        self.assertNotIn("kano_profile.tracker", sys.modules)

    def test_controller_full_sequence_and_intro_tour(self):
        log = []
        stages = [FakeStage(sid, log) for sid in self.mod.STAGE_IDS]
        win = FakeWindow()
        ctl = self.mod.WelcomeController(win, stages=stages, tour_intro=True)

        self.assertTrue(ctl.first_stage())
        ctl.next_stage()  # intro tour second_scene
        ctl.next_stage()  # bugs
        ctl.next_stage()  # drag-and-drop
        ctl.next_stage()  # audio-lab
        ctl.next_stage()  # wifi
        ctl.next_stage()  # desktop
        self.assertFalse(win.closed)
        ctl.next_stage()  # complete
        self.assertTrue(win.closed)

        self.assertEqual(
            log,
            [
                ("intro", "first"),
                ("intro", "second"),
                ("bugs", "first"),
                ("drag-and-drop", "first"),
                ("audio-lab", "first"),
                ("wifi", "first"),
                ("desktop", "first"),
            ],
        )

    def test_controller_intro_only_and_start_from(self):
        log = []
        win = FakeWindow()
        ctl = self.mod.WelcomeController(
            win, stages=[FakeStage("intro", log)], tour_intro=True
        )
        ctl.first_stage()
        ctl.next_stage()
        ctl.next_stage()
        self.assertTrue(win.closed)
        self.assertEqual(log, [("intro", "first"), ("intro", "second")])

        log2 = []
        win2 = FakeWindow()
        stages2 = [FakeStage(sid, log2) for sid in self.mod.STAGE_IDS]
        ctl2 = self.mod.WelcomeController(
            win2, start_from="drag-and-drop", stages=stages2, tour_intro=True
        )
        ctl2.first_stage()
        self.assertEqual(log2, [("drag-and-drop", "first")])

        with self.assertRaises(ValueError):
            self.mod.WelcomeController(
                FakeWindow(), start_from="nonexistent", stages=stages2
            ).first_stage()

    def test_audio_lab_media_sounds_present(self):
        media = ROOT / "desktop/first-run/kano_init_flow/stages/audio_lab/media"
        self.assertTrue((media / "kano_boot_up.wav").is_file())
        self.assertTrue((media / "kano_error.wav").is_file())

    def test_desktop_tour_assets_present(self):
        ui_media = ROOT / "desktop/first-run/kano_init_flow/ui/media"
        desk_media = ROOT / "desktop/first-run/kano_init_flow/stages/desktop/media"
        self.assertTrue((ui_media / "kano-world-launcher.png").is_file())
        self.assertEqual(len(list((ui_media / "progress").glob("*.png"))), 21)
        for rel in (
            "wallpapers/clouds-4-3.png",
            "wallpapers/clouds-16-9.png",
            "taskbar/startmenu.png",
            "taskbar/audio-volume-high.png",
            "taskbar/settings-widget.png",
            "taskbar/widget-no-updates.png",
            "taskbar/widget-wifi.png",
            "taskbar/profile-login-widget.png",
            "taskbar/feedback-widget.png",
            "taskbar/home-widget.png",
            "apps/snake.png",
            "apps/pong.png",
            "apps/make-minecraft.png",
            "apps/sonicpi.png",
            "apps/internet-desktop.png",
            "apps/apps.png",
            "apps/kano-homefolder.png",
            "apps/kano-draw.png",
            "apps/linux-story.png",
            "apps/make-light.png",
            "apps/scratch.png",
            "apps/video.png",
        ):
            self.assertTrue((desk_media / rel).is_file(), rel)

    def test_desktop_stage_has_no_kano_world_or_login_imports(self):
        self.assertNotIn("kano_world.functions", sys.modules)
        desk_lines = [
            line
            for line in (
                ROOT / "desktop/first-run/kano_init_flow/stages/desktop/main.py"
            )
            .read_text()
            .splitlines()
            if not line.lstrip().startswith("#")
        ]
        desk_src = "\n".join(desk_lines)
        self.assertNotIn("from kano_world", desk_src)
        self.assertNotIn("from kano_settings", desk_src)
        self.assertNotIn("/usr/share/kano-", desk_src)

    def test_wifi_stage_is_wayland_safe_and_offline_friendly(self):
        wifi_src = (
            ROOT / "desktop/first-run/kano_init_flow/stages/wifi/main.py"
        ).read_text()
        self.assertNotIn("Gtk.Socket", wifi_src)
        self.assertNotIn("kano-wifi-gui", wifi_src)
        self.assertNotIn("kano_profile.tracker", wifi_src)
        self.assertNotIn("shell=True", wifi_src)
        self.assertNotIn("sudo ", wifi_src)
        self.assertNotIn("help.kano.me", wifi_src)

    def test_first_run_per_user_completion_and_preview_isolation(self):
        import json
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            user_a = pathlib.Path(tmp) / "user_a" / ".init-flow.json"
            user_b = pathlib.Path(tmp) / "user_b" / ".init-flow.json"

            # Missing or malformed status file is treated as not completed
            self.assertFalse(self.mod.is_first_run_completed(user_a))
            user_a.parent.mkdir(parents=True)
            user_a.write_text("{broken json", encoding="utf-8")
            self.assertFalse(self.mod.is_first_run_completed(user_a))

            # Preview mode never writes completion and stays read_only
            log = []
            preview_win = FakeWindow()
            preview_ctl = self.mod.WelcomeController(
                preview_win,
                stages=[FakeStage("intro", log)],
                tour_intro=False,
                first_run=False,
                status_path=user_b,
            )
            self.assertTrue(preview_ctl.read_only)
            preview_ctl.first_stage()
            preview_ctl.next_stage()
            self.assertTrue(preview_win.closed)
            self.assertFalse(user_b.exists())

            # First-run mode allows saving and marks only that user completed
            win_a = FakeWindow()
            ctl_a = self.mod.WelcomeController(
                win_a,
                stages=[FakeStage("intro", log), FakeStage("desktop", log)],
                tour_intro=False,
                first_run=True,
                status_path=user_a,
            )
            self.assertFalse(ctl_a.read_only)
            ctl_a.first_stage()
            ctl_a.next_stage()
            ctl_a.next_stage()
            self.assertTrue(win_a.closed)
            self.assertTrue(self.mod.is_first_run_completed(user_a))
            self.assertFalse(self.mod.is_first_run_completed(user_b))
            data = json.loads(user_a.read_text(encoding="utf-8"))
            self.assertEqual(data, {"location": "desktop", "completed": True})

    def test_autostart_desktop_entry_has_no_hardcoded_user_home(self):
        entry = ROOT / "desktop/first-run/xdg/sunquestos-welcome.desktop"
        text = entry.read_text(encoding="utf-8")
        self.assertIn("--first-run", text)
        self.assertNotIn("/home/", text)

    def test_modernized_css_has_no_legacy_font_or_window_rules(self):
        css_files = [
            ROOT / "desktop/first-run/kano_init_flow/stages/intro/css/intro.css",
            ROOT / "desktop/first-run/kano_init_flow/stages/desktop/css/style.css",
            ROOT / "desktop/first-run/kano_init_flow/ui/css/scene.css",
            ROOT / "desktop/first-run/kano_init_flow/ui/css/speech_bubble.css",
            ROOT / "desktop/first-run/kano_init_flow/ui/css/profile_world_icon.css",
            ROOT / "desktop/first-run/kano_init_flow/kw_slideshow/css/style.css",
        ]
        legacy_font = re.compile(r"font:\s*Bariol\s+(?:[Bb]old\s+)?\d+px")
        for css_path in css_files:
            text = re.sub(r"/\*.*?\*/", "", css_path.read_text(), flags=re.S)
            self.assertNotRegex(text, legacy_font, str(css_path))
            self.assertNotIn("GtkWindow", text, str(css_path))
            self.assertNotIn("GtkButton", text, str(css_path))


if __name__ == "__main__":
    unittest.main()
