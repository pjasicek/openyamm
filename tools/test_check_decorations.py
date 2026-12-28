#!/usr/bin/env python3
"""check_decorations.py on small made-up asset trees: what it reports, and what it leaves alone."""
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import check_decorations

ROWS = [(1, 'null', '0', 0), (14, 'pending', '0', 1), (15, 'party start', 'DontDraw', 0), (20, 'rock', '0', 100),
        (21, 'urn', '0', 101), (22, 'vase', '0', 102), (23, 'smoke', 'EmitSmoke', 0), (24, 'oldcard', '0', 103),
        (25, 'twin', '0', 100)]


class CheckDecorations(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.assets = Path(directory.name)
        self.write('engine/data_tables/decoration_data.txt', ''.join(
            '\t'.join([str(number), name, name, *'00000000', flags, str(sprite), '-',
                       'FlourSack' if name == 'rock' else '']) + '\n' for number, name, flags, sprite in ROWS))
        self.write('engine/rendering/sprite_frame_data_common.yml', ''.join(
            f'  - sprite_id: {sprite}\n    frames:\n      - texture_name: "{picture}"\n'
            for sprite, picture in ((1, 'pending'), (100, 'rock'), (101, 'urn'), (102, 'vase'), (103, 'oldcard'))))
        self.write('engine/sprites/oldcard0.png', '')
        self.write('engine/models/rock.glb', '')
        self.write('engine/models/vase.glb', '')
        self.bind('decorations.yml', 'rock', 'vase')
        self.bind('indoor_decorations.yml', 'vase')

    def write(self, path, content):
        path = self.assets / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def bind(self, manifest, *names):
        self.write('engine/models/' + manifest, 'decorations:\n' + ''.join(
            f'- {{name: {name}, model: engine/models/{name}.glb}}\n' for name in names))

    def outdoor(self, *entities, world='xeen', script=''):
        self.write(f'worlds/{world}/maps/m1.odm', '')
        self.write(f'worlds/{world}/maps/m1.scene.yml', 'entities:\n' + ''.join(
            f'  - entity_index: {i}\n    name: "{name}"\n    decoration_list_id: {number}\n'
            for i, (name, number) in enumerate(entities)))
        self.write(f'worlds/{world}/events/maps/m1.lua', script)

    def findings(self):
        found, _, _ = check_decorations.check(self.assets, workers=1)
        return sorted((kind, name) for kind, _, _, name, _ in found)

    def test_drawn_and_harmless_rows_are_left_alone(self):
        self.outdoor(('rock', 19), ('oldcard', 23), ('party start', 13), ('smoke', 22), ('', 13), ('null', 0),
                     ('floursack', 13))
        self.assertEqual(self.findings(), [])

    def test_no_model_and_no_picture(self):
        self.outdoor(('urn', 20), ('torch2', 13))
        self.assertEqual(self.findings(), [('INVISIBLE', 'torch2 (pending)'), ('INVISIBLE', 'urn')])

    def test_script_and_overlay(self):
        self.outdoor(('rock', 19), script='evt.SetSprite(5, 1, "urn")\nevt.SetSprite(5, 0, "0")\n')
        self.write('worlds/xeen/maps/m1_more.scene.yml',
                   'authored_content:\n  entities:\n    - name: urn\n      decoration_list_id: 20\n')
        self.assertEqual(self.findings(), [('INVISIBLE', 'urn')] * 2)

    def test_object_named_like_another_decoration(self):
        self.outdoor(('rock', 21))
        self.assertEqual(self.findings(), [('WRONG NAME', 'rock')])

    def test_original_maps_are_read_by_name(self):
        self.outdoor(('rock', 21), world='mm6')
        self.assertEqual(self.findings(), [])

    def test_missing_model_file_and_clashes(self):
        self.outdoor(('rock', 19), ('twin', 24), ('vase', 21))
        (self.assets / 'engine/models/vase.glb').unlink()
        self.write('engine/models/twin.glb', '')
        self.bind('decorations.yml', 'rock', 'rock', 'twin', 'vase')
        self.assertEqual(self.findings(), [('CLASH', 'rock'), ('CLASH', 'rock + twin'), ('MISSING FILE', 'vase')])

    def test_dungeon_reads_its_own_manifest(self):
        self.write('worlds/xeen/maps/d1.blv', '')
        placed = {'payload': {'entities': [{'name': 'boulder_1', 'decoration_list_id': 19},
                                           {'name': 'vase_1', 'decoration_list_id': 21}]}}
        with mock.patch.object(check_decorations, 'parse_blv_file', return_value=placed):
            self.assertEqual(self.findings(), [('INVISIBLE', 'boulder_1 (rock)')])


if __name__ == '__main__':
    unittest.main()
