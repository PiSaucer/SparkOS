"""Exercise the actual LÖVE profile bridge against isolated learner data."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sunquestos_core.profiles import ProfileStore


class GameProfileTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.data = self.home / "custom data"
        self.store = ProfileStore(self.home / ".kanoprofile")

    def launch(self, game):
        output = subprocess.check_output(
            [sys.executable, "-B", ROOT / "compatibility/bin/kano-profile-cli",
             "game_profile", game],
            env=dict(os.environ, HOME=str(self.home), XDG_DATA_HOME=str(self.data)),
            text=True,
        )
        return tuple(map(int, output.strip().split(",")))

    def sprite(self, game):
        return self.data / "love" / game / "res/images/avatar.png"

    def test_shared_sprite_and_saved_edits(self):
        self.store.set_avatar("judoka", {"judoka-suits": "Suit_Dark"}, "park")
        for game in ("kanoOverworld", "kanoPong"):
            self.assertEqual(self.launch(game), (1, 0, 1))
        sheet = self.sprite("kanoPong")
        with Image.open(sheet) as sprite:
            self.assertEqual(sprite.size, (128, 160))
        original = sheet.read_bytes()
        self.assertEqual(original, self.sprite("kanoOverworld").read_bytes())
        self.store.set_avatar("judoka", {"judoka-suits": "Suit_White"}, "park")
        self.launch("kanoPong")
        self.assertNotEqual(original, sheet.read_bytes())
        self.launch("kanoOverworld")
        self.assertEqual(sheet.read_bytes(), self.sprite("kanoOverworld").read_bytes())

    def test_challenge_xp_is_shared_but_match_score_is_separate(self):
        self.store.advance_make_pong(8)
        self.assertEqual(self.launch("kanoPong"), (1, 84, 1))
        self.store.save_minigame("pong_result", "3,1")
        self.assertEqual(self.launch("kanoOverworld"), (1, 84, 1))
        self.store.advance_make_pong(10)
        self.assertEqual(self.launch("kanoPong"), (2, 154, 1))
        self.assertEqual(self.launch("kanoOverworld"), (2, 154, 1))
        self.assertEqual(self.store.get("love-minigames", "pong_result"), "3,1")

    def test_discovery_is_distinct_from_xp_and_preserves_state(self):
        path = self.store.root / "apps/kano-overworld/state.json"
        path.parent.mkdir(parents=True)
        path.write_text('{"existing": true}')
        self.store.save_story_progress(40)
        self.assertEqual(self.store.read_app("kano-overworld"),
                         {"existing": True, "discovered": 40})
        with self.assertRaises(ValueError):
            self.store.save_story_progress(101)
        self.assertEqual(self.store.get("kano-overworld", "discovered"), 40)
        self.assertEqual(self.launch("kanoOverworld"), (1, 0, 1))

    def test_unsupported_character_keeps_xp_and_requests_fallback(self):
        self.store.set_avatar("missing", {}, "park")
        self.store.advance_make_pong(1)
        self.assertEqual(self.launch("kanoPong"), (1, 5, 0))
        self.assertFalse(self.sprite("kanoPong").exists())


if __name__ == "__main__":
    unittest.main()
