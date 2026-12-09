import tempfile
import unittest
from pathlib import Path

import numpy as np

import land_shade
from bake_geometry import rgbm


class LandShadeTests(unittest.TestCase):
    def test_runs_cut_at_control_flow_and_skip_comments_strings_and_shown_cogs(self):
        script = (
            'RegisterEvent(2, nil, function()\n'
            '    if not IsQBitSet(QBit(10)) then -- if hidden, evt.SetFacetBit(99, FacetBits.Invisible, 1)\n'
            '        evt.SetFacetBit(12, FacetBits.Invisible, 1)\n'
            '        evt.SetFacetBit(13, FacetBits.Invisible, 1)\n'
            '        evt.SetFacetBit(10, FacetBits.Invisible, 0)\n'
            '        evt.StatusText("if then end evt.SetFacetBit(98, FacetBits.Invisible, 1)")\n'
            '        return\n'
            '    end\n'
            '    evt.SetFacetBit(10, FacetBits.Invisible, 1) evt.SetFacetBit(11, FaceAttribute.Invisible, true)\n'
            '    evt.SetFacetBit(0, FacetBits.Invisible, 1)\n'
            '    evt.SetFacetBit(cog, FacetBits.Invisible, 1)\n'
            'end)\n')
        self.assertEqual(land_shade.hide_runs(script), [frozenset({12, 13}), frozenset({10, 11})])

    def test_groups_are_the_standing_cogs_hidden_in_the_same_runs(self):
        runs = [frozenset({1, 2}), frozenset({1, 2, 3, 4}), frozenset({3, 4}), frozenset({5, 6}), frozenset({7})]
        # 6 stands hidden at load: no group; 7 alone; 1+2 and 3+4 are always hidden together.
        self.assertEqual(land_shade.hide_groups(runs, {1, 2, 3, 4, 5, 7}), [(1, 2), (3, 4), (5,), (7,)])
        self.assertEqual(land_shade.hide_groups(runs[:2], {1, 2, 3}), [(1, 2), (3,)])

    def test_script_runs_read_the_map_script_and_its_supplement(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = root / 'worlds/mm8/events/maps'
            scripts.mkdir(parents=True)
            (scripts / 'out02.lua').write_text('evt.SetFacetBit(10, FacetBits.Invisible, 1)\n')
            (scripts / 'out02_mmmerge.lua').write_text('evt.SetFacetBit(30, FaceAttribute.Invisible, true)\n')
            self.assertEqual(land_shade.script_hide_runs(root, 'mm8', 'out02.odm'), [{10}, {30}])
            self.assertEqual(land_shade.script_hide_runs(root, 'mm8', 'out09.odm'), [])

    def test_destructibles_are_runs_of_their_cogs_and_thin_ones_their_faces(self):
        face = lambda cog, attributes=0: {'cog_number': cog, 'attributes': attributes}  # noqa: E731
        bmodels = [{'faces': [face(0), face(0)]}, {'faces': [face(5), face(5), face(9, 0x2000)]},
                   {'faces': [face(6)]}, {'faces': [face(7), face(7)]}, {'faces': [face(0), face(8)]}]
        binding = lambda first, *more: {'bmodel_index': first, 'auxiliary_bmodel_indices': list(more)}  # noqa: E731
        runs, thin = land_shade.destructible_runs(bmodels, [
            {'source_name': 'thing:ice', 'binding': binding(1, 2)},
            {'source_name': 'thing:pane', 'binding': binding(3), 'thin': True}])
        # The ice block's standing faces (9 starts hidden) are one run; the pane's faces cast nothing.
        self.assertEqual(runs, [frozenset({5, 6})])
        self.assertEqual(thin, {(3, 0), (3, 1)})
        # A map without destructibles: nothing changes.
        self.assertEqual(land_shade.destructible_runs(bmodels, []), ([], set()))
        # With the script's runs: one group of both cogs, whichever hides them.
        self.assertEqual(land_shade.hide_groups([frozenset({7})] + runs, {5, 6, 7}), [(5, 6), (7,)])
        with self.assertRaisesRegex(ValueError, 'without a cog'):
            land_shade.destructible_runs(bmodels, [{'source_name': 'thing:x', 'binding': binding(4)}])
        with self.assertRaisesRegex(ValueError, 'shares cogs'):
            land_shade.destructible_runs(bmodels + [{'faces': [face(6)]}],
                                         [{'source_name': 'thing:x', 'binding': binding(2)}])
        with self.assertRaisesRegex(ValueError, 'does not have'):
            land_shade.destructible_runs(bmodels, [{'source_name': 'thing:x', 'binding': binding(7)}])

    def test_grid_maps_rows_north_to_south(self):
        grid = land_shade.TerrainGrid(128, 1024)
        self.assertEqual(grid.world(0, 0), (-32768, 32768))
        column, row = grid.texel(32256, -32256)
        self.assertAlmostEqual(column, 1023)
        self.assertAlmostEqual(row, 1023)
        x0, y0, x1, y1 = grid.window((-512, -512, 512, 512), reach=0)
        self.assertTrue(x0 < 512 < x1 and y0 < 512 < y1 and x1 - x0 < 24 and y1 - y0 < 24)
        self.assertTrue(grid.contains((500, 500, 10, 10), *grid.world(505, 509)))
        self.assertFalse(grid.contains((500, 500, 10, 10), *grid.world(511, 505)))

    def test_changed_rect_is_the_moved_texels_in_the_window_with_a_margin(self):
        base = {'sun': np.zeros((32, 32, 4), np.float32), 'sky': np.zeros((32, 32, 4), np.float32)}
        state = {term: page.copy() for term, page in base.items()}
        state['sky'][10:13, 5:8, 1] = 0.2
        state['sun'][20, 30, 0] = 0.05  # a lone texel: noise
        state['sun'][25, 10:13, 0] = 0.005  # under the threshold
        state['sun'][2, 2, 0] = 0.5  # outside the window
        self.assertEqual(land_shade.changed_rect(base, state, (4, 4, 32, 32), margin=2), (2, 7, 9, 9))
        self.assertIsNone(land_shade.changed_rect(base, base, (0, 0, 32, 32)))

    def test_overlapping_patches_cluster_and_bake_every_combination(self):
        rects = [(0, 0, 10, 10), (8, 8, 10, 10), (40, 40, 4, 4), None, (17, 0, 4, 4)]
        # 4 overlaps the rectangle round 0 and 1 though neither of them.
        self.assertEqual(land_shade.clusters(rects), [[0, 1, 4]])
        names = [(1,), (2,), (3,), (4,), (5,)]
        self.assertEqual(land_shade.combined_states([0, 1, 4], names), [[0, 1], [0, 4], [1, 4], [0, 1, 4]])
        with self.assertRaisesRegex(ValueError, r'\[1\], \[2\], \[3\], \[4\], \[5\]'):
            land_shade.combined_states([0, 1, 2, 3, 4], names)

    def test_a_combined_patch_stops_short_of_another_clusters(self):
        inner = (10, 10, 20, 20)
        # grown 10 each way; another patch lies east of the cluster, one far north-west
        self.assertEqual(land_shade.keep_clear((0, 0, 40, 40), inner, [(34, 12, 4, 4), (100, 100, 5, 5)]),
                         (0, 0, 34, 40))
        self.assertEqual(land_shade.keep_clear((0, 0, 40, 40), inner, []), (0, 0, 40, 40))
        with self.assertRaisesRegex(ValueError, 'overlaps another'):
            land_shade.keep_clear((0, 0, 40, 40), inner, [(15, 15, 2, 2)])

    def test_overlapping_states_need_their_union(self):
        a = {'groups': [0], 'rect': (0, 0, 10, 10)}
        b = {'groups': [1], 'rect': (5, 5, 10, 10)}
        with self.assertRaisesRegex(ValueError, 'overlap without a state of both'):
            land_shade.check_states([a, b], [(1,), (2,)])
        land_shade.check_states([a, b, {'groups': [0, 1], 'rect': (0, 0, 15, 15)}], [(1,), (2,)])

    def test_file_round_trip(self):
        page = rgbm(np.full((8, 8, 4), 0.25, np.float32))
        sun = land_shade.patch(page, 8, (2, 3, 4, 2))
        state = {'groups': [0], 'rect': (2, 3, 4, 2), 'sun': sun, 'sky': sun, 'direct': sun,
                 'probes': [(7, [0.5] * 10)]}
        data = land_shade.land_shade_file(11, 22, 8, [([4, 5], [100, 101, 102])], [state])
        read = land_shade.read_land_shade(data)
        self.assertEqual((read['geometry'], read['lighting_hash'], read['size']), (11, 22, 8))
        self.assertEqual(read['groups'], [([4, 5], [100, 101, 102])])
        self.assertEqual(read['states'][0]['rect'], (2, 3, 4, 2))
        self.assertEqual(read['states'][0]['sun'], sun)
        self.assertEqual(read['states'][0]['probes'], [(7, [0.5] * 10)])
        # 8 texels of one value: one repeated span.
        self.assertEqual(len(sun), 5)


if __name__ == '__main__':
    unittest.main()
