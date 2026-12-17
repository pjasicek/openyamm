import unittest

import numpy as np

import black_faces
from black_faces import (Occluders, bilinear, black_open_faces, black_share, open_sky_share, standing_triangles,
                         texture_darkness)


def quad(x0, y0, x1, y1, z):
    """A floor facing up (counter-clockwise seen from above)."""
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


class BlackFaceTests(unittest.TestCase):
    def test_bilinear_reads_texel_centres_and_blends_between(self):
        light = np.array([[0.0, 1.0], [2.0, 3.0]])
        self.assertAlmostEqual(float(bilinear(light, 0.5, 0.5)), 0.0)
        self.assertAlmostEqual(float(bilinear(light, 1.5, 1.5)), 3.0)
        self.assertAlmostEqual(float(bilinear(light, 1.0, 0.5)), 0.5)
        # Clamped beyond the edge texels.
        self.assertAlmostEqual(float(bilinear(light, -4.0, 0.5)), 0.0)

    def test_black_share_counts_the_black_half_of_a_face(self):
        light = np.zeros((4, 8))
        light[:, 4:] = 1.0
        points = quad(0, 0, 8, 4, 0)
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        self.assertAlmostEqual(black_share(light, uvs, points), 0.5, delta=0.1)
        self.assertEqual(black_share(np.ones((4, 8)), uvs, points), 0.0)

    def test_open_sky_share_sees_a_roof(self):
        floor = quad(0, 0, 100, 100, 0)
        open_air = Occluders(np.zeros((0, 3, 3)))
        self.assertAlmostEqual(open_sky_share(open_air, floor), 1.0)
        # A wide roof just above it hides the sky.
        roof = [[(-5000, -5000, 50), (5000, -5000, 50), (5000, 5000, 50)],
                [(-5000, -5000, 50), (5000, 5000, 50), (-5000, 5000, 50)]]
        self.assertEqual(open_sky_share(Occluders(np.array(roof, dtype=float)), floor), 0.0)
        # A face looking down sees no sky.
        self.assertEqual(open_sky_share(open_air, list(reversed(floor))), 0.0)

    def test_terrain_blocks_rays_into_a_hill(self):
        heights = [0] * (128 * 128)
        # A wall of terrain 64 steps high east of x = 512 (grid column 65 on).
        for row in range(128):
            for column in range(65, 128):
                heights[row * 128 + column] = 64
        wall = [(400, 0, 0), (400, 100, 0), (400, 100, 100), (400, 0, 100)]  # faces +x, into the hill
        occluders = Occluders(np.zeros((0, 3, 3)), heights)
        self.assertLess(open_sky_share(occluders, wall), 0.25)
        self.assertGreater(open_sky_share(Occluders(np.zeros((0, 3, 3))), wall), 0.25)

    def test_black_open_faces_lists_only_black_faces_under_the_sky(self):
        floor = quad(0, 0, 100, 100, 0)
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        dark, lit = np.zeros((4, 4)), np.ones((4, 4))
        open_air = Occluders(standing_triangles([]))
        faces = [(0, 0, floor, uvs, 2, 'stone'), (0, 1, floor, uvs, 4, 'stone'), (0, 2, floor, uvs, 2, 'solid01')]
        found = black_open_faces(faces, {2: dark, 4: lit}, open_air, dark_textures={'solid01'})
        self.assertEqual([(entry['model'], entry['face']) for entry in found], [(0, 0)])
        self.assertEqual(found[0]['black_share'], 1.0)

    def test_dark_texture(self):
        black = np.zeros((2, 2, 4))
        black[..., 3] = 1
        self.assertLess(texture_darkness(black), black_faces.DARK_TEXTURE)
        # Magenta is a cut-out, not colour.
        magenta_and_grey = np.array([[[1.0, 0.0, 1.0, 1.0], [0.5, 0.5, 0.5, 1.0]]])
        self.assertAlmostEqual(texture_darkness(magenta_and_grey), 0.5)


if __name__ == '__main__':
    unittest.main()
