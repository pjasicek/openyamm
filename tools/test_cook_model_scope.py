import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cook_models
from cook_models import source_models


class ModelCookScopeTest(unittest.TestCase):
    def test_full_production_cook_and_project_cook(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine = root / 'engine/models/common.glb'
            mounted = root / 'worlds/live/world_items/models/drop.glb'
            preview = root / 'worlds/preview/models/actor.glb'
            for path in (engine, mounted, preview):
                path.parent.mkdir(parents=True)
                path.touch()
            self.assertEqual(source_models(root, None, {'live'}), [engine, mounted])
            self.assertEqual(source_models(root, 'worlds/preview/*', {'live'}), [preview])
            self.assertEqual(source_models(root, None), [engine, mounted, preview])

    def run_cook(self, root, *arguments):
        log = io.StringIO()
        with patch.object(cook_models, 'ROOT', root), contextlib.redirect_stdout(log), \
                patch('sys.argv', ['cook_models.py', '--profile', 'desktop', '--rules',
                                   str(Path(cook_models.__file__).parent / 'cook/model_textures.yml'), *arguments]):
            return cook_models.main(), log.getvalue()

    def test_a_clone_without_model_sources_keeps_its_cooked_models(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / 'assets_source').mkdir()
            cooked = root / 'assets_dev/engine/models/common.glb'
            cooked.parent.mkdir(parents=True)
            cooked.write_bytes(b'cooked')
            result, log = self.run_cook(root)
            self.assertEqual(result, 0)
            self.assertIn('assets_source is not checked out', log)
            self.assertEqual(cooked.read_bytes(), b'cooked')
            # A wrong folder or filter stays an error.
            with self.assertRaises(SystemExit):
                self.run_cook(root, '--only', 'worlds/none/*')
            with self.assertRaises(SystemExit):
                self.run_cook(root, '--source', str(root / 'missing'))


if __name__ == '__main__':
    unittest.main()
