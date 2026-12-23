"""Unit tests for the restored Profile Quests and Projects screens."""
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
for folder in ("compatibility/learner", "src", "core/profiles", "core/toolset"):
    p = str(ROOT / folder)
    if p not in sys.path:
        sys.path.insert(0, p)


class ProfileQuestsAndProjectsTests(unittest.TestCase):
    def test_menubar_enables_quests_and_projects(self):
        menu_src = (
            ROOT / "core/profiles/kano_profile_gui/MenuBar.py"
        ).read_text(encoding="utf-8")
        self.assertIn("PROJECTS_STR =", menu_src)
        self.assertIn("MenuBar.PROJECTS_STR", menu_src)
        self.assertIn("MenuBar.QUESTS_STR", menu_src)
        self.assertIn("os.path.exists(num_path)", menu_src)

    def test_projects_gallery_is_safe_and_isolated_by_home(self):
        import gi
        gi.require_version("Gtk", "3.0")
        from kano_i18n.init import install
        install("kano-profile")
        from kano_profile_gui import projects

        proj_src = (
            ROOT / "core/profiles/kano_profile_gui/projects.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn("kdesk", proj_src)
        self.assertNotIn("launch_project", proj_src)
        self.assertNotIn("shell=True", proj_src)

        with tempfile.TemporaryDirectory() as tmp:
            home = pathlib.Path(tmp)
            pong_dir = home / "Pong-content"
            pong_dir.mkdir(parents=True)
            (pong_dir / "my-game.xml").write_text("<xml/>", encoding="utf-8")
            (pong_dir / "ignore.txt").write_text("nope", encoding="utf-8")

            found = projects.list_local_projects(home=str(home))
            matches = [p for p in found if p["app"] == "make-pong"]
            self.assertEqual(len(matches), 1)
            self.assertEqual(matches[0]["file"], "my-game.xml")
            self.assertEqual(matches[0]["display_name"], "my-game")


if __name__ == "__main__":
    unittest.main()
