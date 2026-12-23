#!/usr/bin/env python3

import builtins
import sys
import unittest
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "compatibility" / "learner")
)

import kano_i18n.init as i18n


class TestLearnerI18n(unittest.TestCase):

    def test_string_translation(self):
        self.assertEqual(
            i18n.translation_stub("Character Creator"),
            "Character Creator"
        )

    def test_utf8_translation(self):
        self.assertEqual(
            i18n.deferred_translation(
                "Pokémon".encode("utf-8")
            ),
            "Pokémon"
        )

    def test_register_domain(self):
        with tempfile.TemporaryDirectory() as directory:
            i18n.register_domain(
                "test-domain",
                directory
            )

            i18n.install(
                "test-app",
                directory
            )

            self.assertIsNotNone(
                i18n.get_current_translation()
            )

            self.assertIn(
                ("test-domain", directory),
                i18n.REGISTERED_DOMAINS
            )

    def test_duplicate_domain(self):
        i18n.install("test-app")

        i18n.register_domain("test-library")
        i18n.register_domain("test-library")

        self.assertEqual(
            i18n.DOMAINS_TO_REGISTER.count(
                ("test-library", None)
            ),
            1
        )

    def test_global_translation(self):
        i18n.install("test-app")

        self.assertEqual(
            builtins._("Character Creator"),
            "Character Creator"
        )

        self.assertEqual(
            builtins.N_("Save"),
            "Save"
        )

    def test_plural_translation(self):
        i18n.install("test-app")

        self.assertEqual(
            builtins.ngettext("item", "items", 1),
            "item"
        )

        self.assertEqual(
            builtins.ngettext("item", "items", 2),
            "items"
        )


if __name__ == "__main__":
    unittest.main()
