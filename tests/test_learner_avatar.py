#!/usr/bin/env python3

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core.profiles import ProfileStore


class AvatarTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name) / ".kanoprofile"
        self.store = ProfileStore(root=self.root)
        self.store.initialize(username="test-learner")

        self.path = self.root / "profile/profile.json"

    def read_profile(self):
        return json.loads(self.path.read_text())

    def save_avatar(self):
        return self.store.set_avatar(
            "judoka",
            {
                "judoka-hair": "Hair_Dark_Blond",
                "judoka-belts": "Belt_Black",
            },
            "park",
        )

    def test_avatar_saved(self):
        self.save_avatar()

        data = self.read_profile()

        self.assertEqual(data["version"], 2)
        self.assertEqual(data["avatar"][0], "judoka")
        self.assertEqual(data["environment"], "park")
        self.assertEqual(
            data["avatar"][1]["judoka-belts"],
            "Belt_Black",
        )

    def test_identity_preserved(self):
        self.save_avatar()

        self.assertEqual(
            self.read_profile()["username_linux"],
            "test-learner",
        )

    def test_unknown_fields_preserved(self):
        data = self.read_profile()
        data["custom_field"] = {"example": 42}
        self.path.write_text(json.dumps(data))

        self.save_avatar()

        self.assertEqual(
            self.read_profile()["custom_field"],
            {"example": 42},
        )

    def test_invalid_avatar_rejected(self):
        before = self.path.read_bytes()

        with self.assertRaises(ValueError):
            self.store.set_avatar("judoka", None, "park")

        self.assertEqual(self.path.read_bytes(), before)

    def test_persistence_after_reload(self):
        self.save_avatar()

        reopened = ProfileStore(root=self.root)

        self.assertEqual(
            reopened.local_username(),
            "test-learner",
        )

        self.assertEqual(
            self.read_profile()["environment"],
            "park",
        )


if __name__ == "__main__":
    unittest.main()
