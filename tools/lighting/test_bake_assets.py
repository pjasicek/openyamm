from pathlib import Path
import tempfile
import unittest

from bake_assets import bake_texture_paths, dependency_file, liquid_face_colours


class BakeAssetTests(unittest.TestCase):
    def test_merged_package_precedence_and_native_names(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def asset(relative):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
                return path

            active = asset('worlds/mm6/textures/shared.bmp')
            asset('engine/textures/shared.bmp')
            asset('worlds/mm8/textures/shared.bmp')
            engine = asset('engine/textures/base.bmp')
            asset('worlds/mm7/textures/base.bmp')
            other = asset('worlds/mm7/textures/trim11_32.bmp')
            merged = asset('worlds/mm8/textures/PENDING.bmp')
            asset('worlds/mm6/textures/6pending.bmp')
            ground = asset('worlds/mm6/terrain/shared.bmp')
            texture_only = asset('worlds/mm8/textures/WtrTyl.bmp')
            textures, terrain = bake_texture_paths(root, 'mm6')
            self.assertEqual(textures['shared'], active)
            self.assertEqual(textures['base'], engine)
            self.assertEqual(textures['trim11_32'], other)
            self.assertEqual(textures['pending'], merged)
            self.assertEqual(terrain['shared'], ground)
            self.assertEqual(terrain['wtrtyl'], texture_only)
            self.assertNotIn('absent', textures)

    def test_world_texture_originals_resolve_from_assets_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def asset(relative):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
                return path

            runtime = asset('assets_dev/worlds/mm6/textures/runtime.bmp')
            source = asset('assets_source/worlds/mm6/textures/wall.bmp')
            asset('assets_source/worlds/mm7/textures/wall.bmp')
            other = asset('assets_source/worlds/mm7/textures/trim.bmp')
            asset('assets_dev/worlds/mm7/terrain/grass.bmp')
            engine_terrain = asset('assets_source/engine/terrain/dirt.bmp')
            textures, _ = bake_texture_paths(root / 'assets_dev', 'mm6')
            self.assertEqual(textures['runtime'], runtime)
            self.assertEqual(textures['wall'], source)
            self.assertEqual(textures['trim'], other)
            self.assertEqual(textures['dirt'], engine_terrain)
            self.assertEqual(dependency_file(root / 'assets_dev', 'worlds/mm6/textures/wall.bmp'), source)
            self.assertEqual(dependency_file(root / 'assets_dev', 'worlds/mm6/textures/runtime.bmp'), runtime)


    def test_world_liquids_file_colours_its_world_alone(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine = root / 'engine/liquids/liquids.yml'
            engine.parent.mkdir(parents=True)
            engine.write_text('liquids:\n'
                              '  - id: lava\n    kind: lava\n    color: [255, 0, 0]\n    applies_to: [face]\n'
                              '    match:\n      texture_names: [lavatyl]\n')
            world = root / 'worlds/planet/liquids/liquids.yml'
            world.parent.mkdir(parents=True)
            world.write_text('liquids:\n'
                             '  - id: dark_lava\n    kind: lava\n    color: [0, 0, 255]\n    applies_to: [face]\n'
                             '    match:\n      texture_names: [lavatyl, pl_ichor]\n')
            colours, sources = liquid_face_colours(root, 'planet')
            self.assertEqual(colours['lavatyl'], (0.0, 0.0, 1.0))
            self.assertEqual(sources['lavatyl'], world)
            self.assertEqual(sources['pl_ichor'], world)
            colours, sources = liquid_face_colours(root, 'mm7')
            self.assertEqual(colours['lavatyl'], (1.0, 0.0, 0.0))
            self.assertEqual(sources, {'lavatyl': engine})


if __name__ == '__main__':
    unittest.main()
