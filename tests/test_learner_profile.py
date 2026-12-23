import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in (
    "compatibility/learner", "src", "core/profiles", "core/toolset"
)]
from kano_i18n.init import install
install("kano-profile")
from kano_profile import badges
from sunquestos_core import accounts
from sunquestos_core.profiles import ProfileStore


class ProgressTests(unittest.TestCase):
    def test_original_thresholds(self):
        for xp, expected in [(0, (1, 0)), (149, (1, 149/150)), (150, (2, 0)),
                             (300, (3, 0)), (3000, (9, 1)), (3100, (9, 1))]:
            with patch.object(badges, "calculate_xp", return_value=xp):
                self.assertEqual(badges.calculate_kano_level()[:2], expected)
                low, current, high = badges.calculate_min_current_max_xp()
                self.assertTrue(low <= current < high)

    def test_local_rules(self):
        with patch.object(badges, "Quests") as quests, patch.object(badges, "load_app_state") as load:
            quests.return_value.evaluate_xp.return_value = 0
            load.side_effect = lambda app: ({"level": 3, "highest_score": 100}
                                            if app == "make-snake" else {})
            self.assertEqual(badges.calculate_xp(), 21)
            load.side_effect = None
            load.return_value = {"level": "bad", "highest_score": [], "groups": None}
            self.assertEqual(badges.calculate_xp(), 0)


class DashboardTests(unittest.TestCase):
    def test_header_and_app_tile_launch_full_profile(self):
        backend = ROOT / "desktop/dashboard/port/captured/glue/backend"
        with patch.dict("os.environ", SUNQUESTOS_ROOT=str(ROOT)):
            commands = runpy.run_path(str(backend / "commands.py"))
        for program, args in (("kano-dashboard-xapp", ["kano-profile-gui"]),
                              ("kano-profile", [])):
            command, cwd = commands["resolve"](program, args)
            self.assertEqual(cwd, ROOT)
            self.assertEqual(command, ["/usr/bin/python3", str(ROOT / "scripts/run-profile.py"),
                                       "--profile"])


class AccountTests(unittest.TestCase):
    def test_invalid_or_existing_login(self):
        for name in ("", "root", "user name", "-u", "../test", "x"*33):
            with self.assertRaises(ValueError):
                accounts.validate_login(name)

    @patch.object(accounts.subprocess, "Popen")
    def test_password_terminal(self, launch):
        accounts.password()
        self.assertEqual(launch.call_args.args[0][-1], "/usr/bin/passwd")
        accounts.password(True)
        self.assertEqual(launch.call_args.args[0][2:],
                         ["/usr/bin/pkexec", "/usr/bin/passwd", "--", accounts.identity()[0]])

    def test_identity_and_cancellation(self):
        with tempfile.TemporaryDirectory() as root:
            store = ProfileStore(root)
            store.set_avatar("test", {}, "blue")
            store.set_identity("learner", "Learner")
            path = Path(root) / "profile/profile.json"
            before = path.read_bytes()
            self.assertEqual(json.loads(before)["avatar"], ["test", {}])
            with patch.object(accounts, "ProfileStore", return_value=store), patch.object(
                    accounts.subprocess, "run", side_effect=accounts.subprocess.CalledProcessError(1, "chfn")):
                with self.assertRaises(accounts.subprocess.CalledProcessError):
                    accounts.change_display_name("Test cancellation")
            self.assertEqual(before, path.read_bytes())

    def test_autologin_plan(self):
        migration = runpy.run_path(str(ROOT / "scripts/rename-learner.py"))
        changes = migration["autologin_changes"]
        with tempfile.TemporaryDirectory() as root:
            desk, tty = Path(root)/"desk", Path(root)/"tty"
            desk.write_text("autologin-user=learner\nautologin-user=learner2\n")
            tty.write_text("ExecStart=-/sbin/agetty --autologin learner --noclear %I\n")
            with patch.dict(changes.__globals__, LIGHTDM=desk, GETTY=tty):
                commands = list(changes("learner", "newname"))
                self.assertEqual(len(commands), 2)
                for command in commands:
                    accounts.subprocess.run(command, check=True)
                self.assertEqual(desk.read_text(), "autologin-user=newname\nautologin-user=learner2\n")
                self.assertIn("--autologin newname ", tty.read_text())


if __name__ == "__main__":
    unittest.main()
