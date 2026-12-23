#!/usr/bin/env python3
"""Tests for bundled-only learner content."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "compatibility" / "learner")
)

from kano_content.api import ContentManager


class TestOfflineContent(unittest.TestCase):

    def test_local_manager(self):
        manager = ContentManager.from_local()
        self.assertIsInstance(manager, ContentManager)

    def test_character_packs(self):
        manager = ContentManager.from_local()

        for spec in (
            "kano-character-v2",
            "kano-character-category-v2",
            "kano-character-items-v2",
        ):
            with self.subTest(spec=spec):
                self.assertEqual(
                    manager.list_local_objects(spec=spec),
                    [],
                )

    def test_independent_results(self):
        manager = ContentManager.from_local()

        objects = manager.list_local_objects()
        objects.append("test")

        self.assertEqual(
            manager.list_local_objects(),
            [],
        )

    def test_no_network(self):
        with patch(
            "socket.socket",
            side_effect=AssertionError("Network access"),
        ):
            manager = ContentManager.from_local()
            self.assertEqual(
                manager.list_local_objects(),
                [],
            )


if __name__ == "__main__":
    unittest.main()
