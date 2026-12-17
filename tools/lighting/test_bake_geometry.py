import unittest

from bake_geometry import (chart_basis, chart_size, convex_hull_2d, covering_faces, face_basis, group_coplanar_faces, newell_normal,
                           pack_lightmap_charts, plane_chart_basis, rle_bgra, strictly_inside,
                           terrain_triangles_on_floors)


class FaceBasisTests(unittest.TestCase):
    def test_collinear_prefix_retains_visible_rectangle(self):
        points = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (2, 0, 2), (0, 0, 2)]
        axis_u, axis_v = face_basis(points)
        self.assertAlmostEqual(sum(value * value for value in axis_u), 1)
        self.assertAlmostEqual(sum(value * value for value in axis_v), 1)
        self.assertAlmostEqual(sum(u * v for u, v in zip(axis_u, axis_v)), 0)
        # Both axes stay in the vertical face plane, with no collapsed chart dimension.
        self.assertEqual(axis_u[1], 0)
        self.assertEqual(axis_v[1], 0)

    def test_duplicate_prefix_is_not_degenerate(self):
        self.assertIsNotNone(face_basis([(0, 0, 0), (0, 0, 0), (2, 0, 0), (0, 2, 0)]))

    def test_entirely_collinear_face_is_degenerate(self):
        self.assertIsNone(face_basis([(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)]))
        self.assertIsNone(face_basis([(0, 0, 0)]))

    def test_winding_is_preserved(self):
        axis_u, axis_v = face_basis([(0, 0, 0), (2, 0, 0), (0, 2, 0)])
        self.assertGreater(axis_u[0] * axis_v[1] - axis_u[1] * axis_v[0], 0)
        axis_u, axis_v = face_basis([(0, 0, 0), (0, 2, 0), (2, 0, 0)])
        self.assertLess(axis_u[0] * axis_v[1] - axis_u[1] * axis_v[0], 0)


class ThinFaceChartTests(unittest.TestCase):
    # Pin 100, MM8 out06 (06n_magic_N face 1): the 45-degree plinth top, 16 units deep along y between the wall and the
    # plinth edge, 11.3 units across.
    STRIP = [(7424, -10688, 112), (7424, -10704, 112), (7696, -10432, 112), (7680, -10432, 112),
             (7616, -10496, 112), (7488, -10624, 112)]

    @staticmethod
    def coords(points, basis):
        return [tuple(sum(p[k] * axis[k] for k in range(3)) for axis in basis) for p in points]

    def test_convex_hull_drops_collinear_corners(self):
        hull = convex_hull_2d([(0, 0), (1, 0), (2, 0), (2, 2), (0, 2), (1, 1)])
        self.assertEqual(hull, [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)])

    def test_thin_diagonal_strip_lies_along_its_chart(self):
        axis_u, axis_v = chart_basis(self.STRIP)
        coords = self.coords(self.STRIP, (axis_u, axis_v))
        spans = sorted(max(c[k] for c in coords) - min(c[k] for c in coords) for k in range(2))
        self.assertAlmostEqual(spans[0], 16 / 2 ** 0.5, places=3)
        self.assertAlmostEqual(spans[1], 272 * 2 ** 0.5, places=3)
        # A texel centre lies inside it at the producer's 32 units per texel.
        self.assertEqual(chart_size(coords, 32), (14, 4))

    def test_chart_basis_keeps_plane_and_winding(self):
        for points in (self.STRIP, list(reversed(self.STRIP))):
            face_u, face_v = face_basis(points)
            axis_u, axis_v = chart_basis(points)
            cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
            for value, expected in zip(cross(axis_u, axis_v), cross(face_u, face_v)):
                self.assertAlmostEqual(value, expected)

    def test_rectangle_keeps_an_edge_aligned_chart(self):
        rectangle = [(0, 0, 0), (100, 0, 0), (100, 0, 40), (0, 0, 40)]
        coords = self.coords(rectangle, chart_basis(rectangle))
        spans = sorted(round(max(c[k] for c in coords) - min(c[k] for c in coords), 6) for k in range(2))
        self.assertEqual(spans, [40, 100])

    def test_chart_without_an_inside_texel_centre_grows(self):
        # The strip in the old axis-aligned chart: every texel centre fell on its edge.
        coords = self.coords(self.STRIP, face_basis(self.STRIP))
        self.assertEqual(chart_size(coords, 32, limit=10), (10, 10))
        width, height = chart_size(coords, 32)
        local = [((u - min(c[0] for c in coords)) / 272 * (width - 1), (v - min(c[1] for c in coords)) / 272
                  * (height - 1)) for u, v in coords]
        self.assertTrue(any(strictly_inside(local, x, y) for x in range(width) for y in range(height)))

    def test_ordinary_face_keeps_its_size(self):
        self.assertEqual(chart_size([(0, 0), (512, 0), (512, 256), (0, 256)], 32), (17, 9))


class CoveredFaceTests(unittest.TestCase):
    # MM8 out06, Boat3RTex_Etr_1: face 62, a sliver of trim, lies inside face 63 of the hull side, facing +x.
    HULL = [(-16000, -16938, 1376), (-16000, -16944, 1376), (-16000, -16948, 1376), (-16000, -16954, 1376),
            (-16000, -16954, 192), (-16000, -16938, 192)]
    SLIVER = [(-16000, -16938, 1376), (-16000, -16946, 1024), (-16000, -16938, 192)]

    def test_sliver_inside_the_hull_side_is_covered(self):
        self.assertEqual(covering_faces([self.SLIVER, self.HULL]), {0: 1})

    def test_back_to_back_or_offset_faces_are_not_covered(self):
        self.assertEqual(covering_faces([list(reversed(self.SLIVER)), self.HULL]), {})
        shifted = [(x + 2, y, z) for x, y, z in self.SLIVER]
        self.assertEqual(covering_faces([shifted, self.HULL]), {})

    def test_overlapping_faces_cover_neither(self):
        # MM7 7out04 Dock4c_E faces 57 and 58: two floors at z 1344 that overlap in part.
        first = [(-13568, -6272, 1344), (-14080, -5888, 1344), (-14592, -6400, 1344), (-13568, -7168, 1344),
                 (-13568, -6912, 1344)]
        second = [(-14080, -5888, 1344), (-14592, -6400, 1344), (-14336, -7040, 1344), (-14080, -7296, 1344),
                  (-13568, -7168, 1344)]
        self.assertEqual(covering_faces([first, second]), {})

    def test_identical_faces_keep_the_first_and_skip_left_out_faces(self):
        self.assertEqual(covering_faces([None, self.HULL, list(self.HULL), self.SLIVER]), {2: 1, 3: 1})


class LightmapChartPackingTests(unittest.TestCase):
    def test_sorts_charts_and_crops_page_dimensions(self):
        placements, dimensions = pack_lightmap_charts([(20, 10), (40, 30), (20, 10)], 64, padding=4)

        self.assertEqual(dimensions, [(56, 56)])
        self.assertEqual(placements[1], (0, 4, 4, 40, 30))
        self.assertEqual(placements[0], (0, 4, 42, 20, 10))
        self.assertEqual(placements[2], (0, 32, 42, 20, 10))

    def test_clamps_oversized_chart_inside_page(self):
        placements, dimensions = pack_lightmap_charts([(100, 80)], 64, padding=4)

        self.assertEqual(placements, [(0, 4, 4, 56, 56)])
        self.assertEqual(dimensions, [(64, 64)])


class LightmapCompressionTests(unittest.TestCase):
    def test_encodes_literal_and_repeated_texels(self):
        a = bytes((1, 2, 3, 4))
        b = bytes((5, 6, 7, 8))
        c = bytes((9, 10, 11, 12))

        self.assertEqual(rle_bgra(a + b + c + c + c + a),
                         bytes((1,)) + a + b + bytes((0x82,)) + c + bytes((0,)) + a)

    def test_splits_spans_at_128_texels(self):
        pixel = bytes((1, 2, 3, 4))
        encoded = rle_bgra(pixel * 129)

        self.assertEqual(encoded, bytes((0xff,)) + pixel + bytes((0,)) + pixel)


class IndoorChartTests(unittest.TestCase):
    def test_floor_and_wall_bases_are_world_aligned(self):
        self.assertEqual(plane_chart_basis((0.0, 0.0, 1.0)), ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)))
        axis_u, axis_v = plane_chart_basis((1.0, 0.0, 0.0))
        self.assertEqual(axis_u, (0.0, 1.0, 0.0))
        self.assertEqual(axis_v, (0.0, 0.0, 1.0))

    def test_newell_normal_follows_winding(self):
        self.assertEqual(newell_normal([(0, 0, 0), (2, 0, 0), (2, 2, 0), (0, 2, 0)]), (0.0, 0.0, 8.0))

    def test_faces_split_at_a_portal_share_a_chart(self):
        up = (0.0, 0.0, 1.0)
        left = [(0, 0, 0), (100, 0, 0), (100, 100, 0), (0, 100, 0)]
        right = [(100, 0, 0), (200, 0, 0), (200, 100, 0), (100, 100, 0)]
        # Back to back with the right one, and a parallel floor one unit higher: neither joins.
        below = [(100, 0, 0), (100, 100, 0), (200, 100, 0), (200, 0, 0)]
        higher = [(200, 0, 1), (300, 0, 1), (300, 100, 1), (200, 100, 1)]
        groups = group_coplanar_faces([(left, up), (right, up), (below, (0.0, 0.0, -1.0)), (higher, up)])
        self.assertEqual(groups, [[0, 1], [2], [3]])

    def test_touching_faces_far_apart_in_l_shape_keep_their_own_charts(self):
        up = (0.0, 0.0, 1.0)
        corridor = [(0, 0, 0), (1000, 0, 0), (1000, 100, 0), (0, 100, 0)]
        branch = [(900, 100, 0), (1000, 100, 0), (1000, 1000, 0), (900, 1000, 0)]
        self.assertEqual(group_coplanar_faces([(corridor, up), (branch, up)]), [[0], [1]])

    def test_first_fit_fills_shelves_before_opening_new_ones(self):
        sizes = [(10, 10)] + [(10, 4)] * 4
        _, best = pack_lightmap_charts(sizes, 64, padding=1)
        placements, first = pack_lightmap_charts(sizes, 64, padding=1, first_fit=True)
        self.assertEqual(first, [(60, 12)])
        self.assertGreater(best[0][1], first[0][1])
        self.assertTrue(all(page == 0 and y == 1 for page, _, y, _, _ in placements))


class TerrainOnFloorTests(unittest.TestCase):
    # Ravenshore (MM8 out02.odm): the crystal stands on a terrain plateau of height 320 (native 10) over a pit, and
    # its four models' DIRTtyl floors at z 320 cover the plateau around the crystal.
    PLATEAU = {81: [10, 10, 10, 10], 82: [10, 3, 5, 10], 83: [10, 6, 3, 10], 84: [10, 3, 4, 10],
               85: [10, 10, 10, 10]}
    FLOORS = [
        [(14336, -10000), (14480, -10000), (14624, -9792), (14544, -9696), (14336, -9696)],
        [(14560, -10208), (14336, -10752), (14752, -10336), (14688, -10224)],
        [(14576, -10080), (14480, -10000), (14336, -10000), (14336, -10752), (14560, -10208)],
        [(14944, -10368), (14864, -10272), (14752, -10336), (14336, -10752), (14944, -10752)],
        [(15408, -9040), (15408, -8704), (15104, -8704), (15104, -9072), (15344, -9128)],
        [(14896, -9136), (15024, -9168), (15104, -9072), (15104, -8704), (14896, -8704)],
        [(14688, -9152), (14336, -8704), (14544, -9360)],
        [(14896, -9136), (14896, -8704), (14336, -8704), (14688, -9152), (14800, -9216)],
        [(14544, -9360), (14336, -9360), (14336, -9696), (14544, -9696), (14624, -9600)],
        [(14544, -9360), (14336, -8704), (14336, -9360)],
        [(15408, -9040), (15616, -9184), (15872, -8704), (15408, -8704)],
        [(15616, -9184), (15680, -9296), (15872, -8704)],
        [(15680, -9296), (15872, -9296), (15872, -8704)],
        [(15552, -9520), (15648, -9760), (15872, -9760), (15872, -9296), (15680, -9296)],
        [(15520, -10288), (15408, -10272), (15296, -10336), (15872, -10752)],
        [(15520, -10288), (15872, -10752), (15600, -10192)],
        [(15600, -10064), (15600, -10192), (15872, -10752), (15872, -10064)],
        [(15648, -9760), (15536, -9824), (15536, -9952), (15600, -10064), (15872, -10064), (15872, -9760)],
        [(15872, -10752), (15296, -10336), (15184, -10272), (14944, -10368), (14944, -10752)],
    ]

    def heights(self):
        heights = [0] * (128 * 128)
        for gy, row in self.PLATEAU.items():
            for offset, height in enumerate(row):
                heights[gy * 128 + 92 + offset] = height
        return heights

    def test_ravenshore_crystal_plaza_corners(self):
        floors = [(320, polygon) for polygon in self.FLOORS]
        # Only the north-east and south-west corner cells hold a triangle flat at 320: the native diagonal of the
        # north-west and south-east corner cells runs through the pit, so neither of their triangles is flat.
        self.assertEqual(terrain_triangles_on_floors(self.heights(), floors), [(94, 81, 0), (92, 84, 1)])

    def test_floor_at_another_height_is_ignored(self):
        self.assertEqual(terrain_triangles_on_floors(self.heights(), [(352, p) for p in self.FLOORS]), [])

    def test_small_floor_inside_one_triangle(self):
        # Cell (64, 63) spans x 0..512, y 0..512; its second triangle is the half nearer the origin.
        flat = [0] * (128 * 128)
        self.assertEqual(terrain_triangles_on_floors(flat, [(0, [(10, 10), (60, 10), (10, 60)])]), [(64, 63, 1)])
        self.assertEqual(terrain_triangles_on_floors(flat, [(32, [(10, 10), (60, 10), (10, 60)])]), [])
