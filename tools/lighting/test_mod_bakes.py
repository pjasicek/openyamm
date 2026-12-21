import tempfile
import unittest
from pathlib import Path
from unittest import mock

import mod_bakes
from stale_bakes import fnv1a64


class ModBakesTest(unittest.TestCase):
    """A mod's bake kept in studio/<project>/bake/ is copied into the mod's maps/ while every recorded source matches,
    and taken out of maps/ once one changed."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        root = Path(self.folder.name)
        self.assets = root / 'assets'
        (self.assets / 'engine').mkdir(parents=True)
        (self.assets / 'engine/sprites.txt').write_text('sprites')
        self.mod = root / 'mod'
        (self.mod / 'maps').mkdir(parents=True)
        (self.mod / 'mod.yml').write_text('id: m\n')
        (self.mod / 'maps/isle.odm').write_bytes(b'geometry')
        self.bake = root / 'studio/isle/bake'
        self.bake.mkdir(parents=True)
        (self.bake / 'isle.lighting').write_bytes(b'pages')
        (self.bake / 'isle.bake.json').write_text('{"profile": {}}')
        (self.bake / 'isle.lamps').write_bytes(b'lamps')
        self.recorded = {name: fnv1a64(path.read_bytes()) for name, path in {
            'worlds/mm7/maps/isle.odm': self.mod / 'maps/isle.odm',
            'worlds/mm7/maps/isle.bake.json': self.bake / 'isle.bake.json',
            'engine/sprites.txt': self.assets / 'engine/sprites.txt',
            'worlds/mm7/maps/isle.lighting': self.bake / 'isle.lighting'}.items()}
        lighting = [(name, self.recorded[name]) for name in
                    ('worlds/mm7/maps/isle.odm', 'worlds/mm7/maps/isle.bake.json', 'engine/sprites.txt')]
        lamps = [(name, self.recorded[name]) for name in ('worlds/mm7/maps/isle.lighting', 'engine/sprites.txt')]
        self.patches = [mock.patch.object(mod_bakes, 'lighting_dependencies', return_value=lighting),
                        mock.patch.object(mod_bakes, 'lamp_dependencies', return_value=lamps)]
        for patch in self.patches:
            patch.start()

    def tearDown(self):
        for patch in self.patches:
            patch.stop()
        self.folder.cleanup()

    def check(self):
        return mod_bakes.check_bake(self.bake / 'isle.lighting', self.mod / 'maps', self.assets, {})

    def test_fresh_bake_is_copied_with_its_lamps_but_not_its_recipe(self):
        self.assertTrue(self.check())
        self.assertEqual((self.mod / 'maps/isle.lighting').read_bytes(), b'pages')
        self.assertEqual((self.mod / 'maps/isle.lamps').read_bytes(), b'lamps')
        self.assertFalse((self.mod / 'maps/isle.bake.json').exists())

    def test_changed_map_takes_the_bake_and_its_lamps_out_of_the_mod(self):
        self.assertTrue(self.check())
        (self.mod / 'maps/isle.odm').write_bytes(b'other geometry')
        self.assertFalse(self.check())
        self.assertFalse((self.mod / 'maps/isle.lighting').exists())
        self.assertFalse((self.mod / 'maps/isle.lamps').exists())

    def test_mod_face_master_tracks_a_staged_bake(self):
        master = self.mod / 'assets/textures_x4/m_wall.png'
        master.parent.mkdir(parents=True)
        master.write_bytes(b'wall')
        mod_bakes.lighting_dependencies.return_value.append(('engine/textures_x4/m_wall.png', fnv1a64(b'wall')))
        self.assertTrue(self.check())
        master.write_bytes(b'new wall')
        self.assertFalse(self.check())
        master.unlink()
        self.assertFalse(self.check())

    def test_changed_game_asset_or_recipe_makes_the_bake_stale(self):
        (self.assets / 'engine/sprites.txt').write_text('other sprites')
        self.assertFalse(self.check())
        (self.assets / 'engine/sprites.txt').write_text('sprites')
        (self.bake / 'isle.bake.json').write_text('{"profile": {"samples": 16}}')
        self.assertFalse(self.check())

    def test_missing_bake_is_stale_and_clears_an_old_copy(self):
        (self.mod / 'maps/isle.lighting').write_bytes(b'old pages')
        (self.bake / 'isle.lighting').unlink()
        self.assertFalse(self.check())
        self.assertFalse((self.mod / 'maps/isle.lighting').exists())

    def test_lamps_the_bake_no_longer_has_leave_the_mod(self):
        self.assertTrue(self.check())
        (self.bake / 'isle.lamps').unlink()
        self.assertTrue(self.check())
        self.assertFalse((self.mod / 'maps/isle.lamps').exists())


if __name__ == '__main__':
    unittest.main()
