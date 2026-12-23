#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Importer tests with synthetic local source, no GUI or real learner profile."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/import-dashboard.py'
spec = importlib.util.spec_from_file_location('dashboard_import', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name)
        self.root = self.parent / 'repo'
        self.source = self.parent / 'dashboard-port'
        self.image = self.parent / 'rootfs'
        self.root.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        (self.root / '.gitignore').write_text('.local/\n')
        self.capture = self.root / 'desktop/dashboard/port/captured'
        self.runtime = self.root / '.local/dashboard-runtime'
        for key, value in [('ROOT', self.root), ('CAPTURED', self.capture), ('RUNTIME', self.runtime)]:
            override = patch.object(module, key, value)
            override.start()
            self.addCleanup(override.stop)
        for name in module.REQUIRED:
            (self.source / 'share' / name).mkdir(parents=True)
            (self.image / 'usr/share' / name).mkdir(parents=True)
        self.rel = 'share/kano-dashboard/KanoDashboard/dashboard.qml'
        self.put(self.source / self.rel, 'Item { visible: false }\n')
        self.put(self.image / 'usr' / self.rel, 'Item { visible: true }\n')
        for name in ('context', 'commands', 'process', 'registry', 'power', 'networking'):
            self.put(self.source / f'backend/{name}.py', 'from pathlib import Path\nSUNQUESTOS = Path.home() / "Projects/SunQuestOS"\n')
        self.put(self.source / 'preview.py', 'print("preview")\n')
        self.put(self.source / 'run.sh', '#!/bin/sh\nexit 0\n')
        self.put(self.source / 'test-context.py', 'print("test")\n')
        self.put(self.source / 'backend/context.py.before-grid-fix', 'backup')
        self.put(self.source / 'share/kano-dashboard/logo.png', 'asset bytes')
        self.put(self.source / 'share/kano-app-catalog/pong.app', '{"hidden": true}\n')
        self.put(self.image / 'usr/share/kano-apps/apps/pong.app', '{"hidden": false}\n')
        self.put(self.source / 'share/kano-dashboard/local.json', '{}\n')
        self.put(self.source / 'user-content/learner.json', 'private')
        self.put(self.source / '.kanoprofile/profile/profile.json', 'private')
        self.put(self.source / 'dashboard-preview.log', 'private')

    @staticmethod
    def put(path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def test_capture_and_rebuild(self):
        module.capture(self.source, self.image)
        manifest = json.loads((self.capture / 'manifest.json').read_text())
        self.assertEqual(len(manifest['patches']), 2)
        self.assertEqual(len(manifest['review_local_only']), 1)
        self.assertTrue((self.capture / 'glue/backend/power.py').is_file())
        self.assertIn('SUNQUESTOS_ROOT', (self.capture / 'glue/backend/commands.py').read_text())
        self.assertTrue((self.runtime / 'share/kano-dashboard/logo.png').is_file())
        self.assertFalse(any(self.capture.rglob('*.png')))
        self.assertFalse(any(self.capture.rglob('*.log')))
        self.assertFalse((self.runtime / 'user-content').exists())
        self.assertFalse((self.runtime / '.kanoprofile').exists())
        self.assertTrue((self.source / '.kanoprofile/profile/profile.json').is_file())
        self.assertFalse((self.capture / 'glue/backend/context.py.before-grid-fix').exists())
        # A second capture must not overwrite either tree.
        with self.assertRaises(RuntimeError):
            module.capture(self.source, self.image)
        # Reapply captured patch to a pristine source file.
        self.put(self.runtime / self.rel, 'Item { visible: true }\n')
        module.sync(self.runtime, self.capture)
        self.assertEqual((self.runtime / self.rel).read_text(), 'Item { visible: false }\n')
        self.put(self.runtime / self.rel, 'unexpected edit')
        with self.assertRaisesRegex(RuntimeError, 'Unexpected runtime'):
            module.sync(self.runtime, self.capture)
        self.assertEqual((self.runtime / self.rel).read_text(), 'unexpected edit')
        self.runtime.rename(self.parent / 'old-runtime')
        module.prepare(self.source)
        self.assertEqual((self.runtime / self.rel).read_text(), 'Item { visible: false }\n')
        self.assertEqual((self.source / self.rel).read_text(), 'Item { visible: false }\n')

    def test_invalid_source_no_capture(self):
        (self.source / 'preview.py').unlink()
        with self.assertRaises(RuntimeError):
            module.capture(self.source, self.image)
        self.assertFalse(self.capture.exists())
        self.assertFalse(self.runtime.exists())

    def test_symlink_escape_rejected(self):
        outside = self.parent / 'outside'
        outside.mkdir()
        (self.source / 'backend/commands.py').unlink()
        (self.source / 'backend/commands.py').symlink_to(outside / 'commands.py')
        with self.assertRaises(ValueError):
            module.capture(self.source, self.image)
        self.assertFalse(self.capture.exists())


if __name__ == '__main__':
    unittest.main()
