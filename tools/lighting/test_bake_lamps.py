import struct
import tempfile
import unittest
from pathlib import Path

import numpy as np

from bake_geometry import rle_bgra
from bake_lamps import (FACE_MARGIN, LIGHT_LIMIT, MIN_RADIUS_TEXELS, Lamps, face_texels, lamp_dependencies, lamp_file,
                        lamp_page_size, read_bake, read_lamps, terrain_points)


def lamp(entity, position, radius, light=(1.2, 0.4, 0.1)):
    return dict(entity=entity, position=list(position), radius=radius, light=list(light), hidden=False)


def unrle(data, pixels):
    """The decoder's rule: a tag's low seven bits count texels less one; a set high bit repeats the next texel."""
    texels = []
    cursor = 0
    while cursor < len(data):
        tag = data[cursor]
        count = (tag & 0x7f) + 1
        cursor += 1
        if tag & 0x80:
            texels += [data[cursor:cursor + 4]] * count
            cursor += 4
        else:
            texels += [data[cursor + i * 4:cursor + i * 4 + 4] for i in range(count)]
            cursor += count * 4
    assert len(texels) == pixels
    return texels


def fixture_bake(sun_size=(8, 8), building_size=(16, 8)):
    """A version-5 paired bake: a terrain pair and a building pair, one quad on the building page, no probes."""
    page = lambda size: rle_bgra(bytes(size[0] * size[1] * 4))  # noqa: E731
    pages = [(sun_size, page(sun_size))] * 2 + [(building_size, page(building_size))] * 2
    # A 512 x 256 floor quad at z = 100 charted over texels (2..10, 2..6) of the building page.
    uvs = [((2 + .5) / 16, (2 + .5) / 8), ((10 + .5) / 16, (2 + .5) / 8),
           ((10 + .5) / 16, (6 + .5) / 8), ((2 + .5) / 16, (6 + .5) / 8)]
    faces = struct.pack('<QIIHHI', 0, 0, 0, 2, 1, 0) + struct.pack('<QIIHHI', 1, 0, 1, 0xffff, 0, 4)
    vertices = b''.join(struct.pack('<ffI', u, v, 0xffffffff) for u, v in uvs + [(0, 0)] * 3)
    page_offset = 96
    face_offset = page_offset + len(pages) * 16
    vertex_offset = face_offset + len(faces)
    pixel_offset = vertex_offset + len(vertices)
    records, payload = bytearray(), bytearray()
    for (width, height), data in pages:
        records += struct.pack('<4I', width, height, pixel_offset + len(payload), len(data))
        payload += data
    name = b'worlds/test/maps/test.odm'
    extension = struct.pack('<6fII', 0, 0, 1, .5, .5, .5, 0, 1) + struct.pack('<IQ', len(name), 7) + name
    extension += struct.pack('<I', 2)
    for (width, height), data in pages[::2]:
        extension += struct.pack('<3I', width, height, len(data)) + data
    header = bytearray(96)
    header[:8] = b'OYMLIT1\0'
    struct.pack_into('<II', header, 8, 5, 96)
    struct.pack_into('<11I', header, 24, 1, 2, len(pages), 2, 7, 0, page_offset, face_offset, vertex_offset,
                     pixel_offset, pixel_offset)
    struct.pack_into('<II4f', header, 72, 0, 1, -2048, 2048, 4096, -4096)
    data = header + records + faces + vertices + payload + extension
    struct.pack_into('<I', data, 68, len(data))
    native = dict(terrain_side=9, height_map=[0] * 81, bmodels=[dict(
        vertices=[dict(x=0, y=0, z=100), dict(x=512, y=0, z=100), dict(x=512, y=256, z=100),
                  dict(x=0, y=256, z=100)],
        faces=[dict(vertex_indices=[0, 1, 2, 3]), dict(vertex_indices=[0, 1, 2])])])
    return bytes(data), native


class LampLightTests(unittest.TestCase):
    def test_light_is_the_dynamic_lights_sum(self):
        lamps = Lamps([lamp(1, (0, 0, 0), 1000), lamp(2, (600, 0, 0), 1000, (0.3, 0.6, 0.9))])
        light, _, _ = lamps.light([(300, 0, 0), (0, 0, 0), (0, 5000, 0)])
        falloff = (1 - 300 ** 2 / 1000 ** 2) ** 2
        np.testing.assert_allclose(light[0], np.array([1.5, 1.0, 1.0]) * falloff)
        np.testing.assert_allclose(light[1], np.array([1.2, 0.4, 0.1]) + np.array([0.3, 0.6, 0.9]) * 0.64 ** 2)
        np.testing.assert_array_equal(light[2], 0)

    def test_direction_follows_the_near_lamp_and_its_share_of_the_light(self):
        lamps = Lamps([lamp(1, (0, 0, 100), 2000), lamp(2, (3000, 0, 400), 6400)])
        _, toward, share = lamps.light([(200, 0, 0), (2900, 0, 0)])
        # Beside the first lamp the direction is toward it, though the large far lamp lights the point as much.
        self.assertLess(toward[0][0], -0.8)
        self.assertGreater(toward[0][2], 0.3)
        self.assertGreater(share[0], 0.3)
        self.assertLess(share[0], 0.8)
        # Under the second lamp nearly all the direction and most of the share are its own.
        self.assertGreater(toward[1][2], 0.9)
        self.assertGreater(share[1], 0.9)

    def test_one_lamp_is_all_the_share(self):
        _, toward, share = Lamps([lamp(1, (0, 0, 500), 2000)]).light([(300, 400, 0)])
        np.testing.assert_allclose(toward[0], np.array([-300, -400, 500]) / np.sqrt(500000))
        self.assertAlmostEqual(share[0], 1)


class LampGeometryTests(unittest.TestCase):
    def test_terrain_texels_follow_the_sun_page_and_the_native_diagonal(self):
        heights = [0] * 9
        heights[4] = 10  # the centre sample of a 3 x 3 terrain
        points = terrain_points(heights, 3, (-512, 512, 1024, -1024), (5, 5), (5, 5))
        np.testing.assert_allclose(points[0, 0], (-512, 512, 0))
        np.testing.assert_allclose(points[4, 4], (512, -512, 0))
        np.testing.assert_allclose(points[2, 2], (0, 0, 320))
        # The middle of a cell lies on its diagonal from the first corner to the last: half the peak in the cell whose
        # last corner is the peak, none in the cells where the peak is another corner (the other diagonal's 160).
        np.testing.assert_allclose(points[1, 1], (-256, 256, 160))
        np.testing.assert_allclose(points[1, 3], (256, 256, 0))
        np.testing.assert_allclose(points[3, 1], (-256, -256, 0))

    def test_a_smaller_lamp_page_lies_over_the_same_ground(self):
        points = terrain_points([0] * 9, 3, (-512, 512, 1024, -1024), (5, 5), (3, 3))
        # Its middle texel is the sun page's middle; its first texel's centre lies between that page's first two.
        np.testing.assert_allclose(points[1, 1][:2], (0, 0))
        self.assertGreater(points[0, 0][0], -512)
        self.assertLess(points[0, 0][0], -256)

    def test_face_texels_lie_on_the_face(self):
        uvs = [(2.5 / 16, 2.5 / 8), (10.5 / 16, 2.5 / 8), (10.5 / 16, 6.5 / 8), (2.5 / 16, 6.5 / 8)]
        points = [(0, 0, 100), (512, 0, 100), (512, 256, 100), (0, 256, 100)]
        column, row, positions = face_texels(uvs, points, 16, 8)
        self.assertEqual((column, row), (2 - FACE_MARGIN, 2 - FACE_MARGIN))
        self.assertEqual(positions.shape, (5 + 2 * FACE_MARGIN, 9 + 2 * FACE_MARGIN, 3))
        np.testing.assert_allclose(positions[FACE_MARGIN, FACE_MARGIN], (0, 0, 100), atol=1e-6)
        np.testing.assert_allclose(positions[-1 - FACE_MARGIN, -1 - FACE_MARGIN], (512, 256, 100), atol=1e-6)
        # The margin continues the face's plane.
        np.testing.assert_allclose(positions[0, 0], (-64, -64, 100), atol=1e-6)

    def test_a_face_without_area_in_the_page_has_no_texels(self):
        self.assertIsNone(face_texels([(.1, .1), (.2, .2), (.3, .3)], [(0, 0, 0), (1, 1, 0), (2, 2, 0)], 16, 8))


class LampFileTests(unittest.TestCase):
    def test_the_file_holds_the_lamps_over_the_bakes_pages(self):
        data, native = fixture_bake()
        lights = [lamp(4, (256, 128, 300), 2400), lamp(5, (0, 0, 50), 100), lamp(6, (0, 0, 50), 2400),
                  dict(lamp(7, (0, 0, 50), 2400), hidden=True)]
        output, counts = lamp_file(data, native, lights, changing=[6],
                                   dependencies={'worlds/test/maps/test.lighting': 9, 'engine/a.txt': 3})
        # Entity 5 is under four terrain texels of radius, 6 changes, 7 starts hidden.
        self.assertEqual(counts['baked'], 1)
        self.assertEqual(counts['left_dynamic'], 3)
        self.assertEqual(counts['smallest_baked_radius'], MIN_RADIUS_TEXELS * 4096 / 7)
        self.assertEqual(output[:8], b'OYMLMP1\0')
        # Version, header length, the bake's geometry hash and length, its pairs, the lamps.
        self.assertEqual(struct.unpack_from('<IIQQII', output, 8),
                         (1, 40, struct.unpack_from('<Q', data, 16)[0], len(data), 2, 1))
        lamps = read_lamps(output)
        self.assertEqual(lamps['dependencies'], [('engine/a.txt', 3), ('worlds/test/maps/test.lighting', 9)])
        self.assertEqual(lamps['lamps'], [(4, 256, 128, 300, 2400, *np.float32([1.2, 0.4, 0.1]).tolist())])
        bake = read_bake(data)
        pages = []
        for pair, page in enumerate(lamps['pages']):
            width, height, light, direction = page
            self.assertEqual((width, height), lamp_page_size(pair, *bake['sizes'][pair]))
            pages.append((unrle(light, width * height), unrle(direction, width * height)))

        # The building page is half its sun page's size; its texel over the quad's centre faces the lamp above it.
        blue, green, red, scale = pages[1][0][2 * 8 + 3]
        expected = np.array([1.2, 0.4, 0.1]) * (1 - (200 ** 2 + 32 ** 2 * 2) / 2400 ** 2) ** 2
        np.testing.assert_allclose(np.array([red, green, blue]) / 255 * scale / 255 * 4, expected, atol=0.01)
        # Stored blue, green, red, alpha: z, y, x and the share.
        z, y, x, share = pages[1][1][2 * 8 + 3]
        np.testing.assert_allclose(np.array([x, y, z]) / 255 * 2 - 1, np.array([-32, -32, 200]) / 42048 ** .5,
                                   atol=0.01)
        self.assertEqual(share, 255)
        # A texel of that page no face covers stays unlit.
        self.assertEqual(pages[1][0][7], bytes([0, 0, 0, 1]))
        self.assertEqual(pages[1][1][7], bytes([128, 128, 128, 0]))

    def test_a_pair_no_lamp_reaches_has_no_page(self):
        data, native = fixture_bake()
        output, counts = lamp_file(data, native, [])
        self.assertEqual(counts['lit_page_pairs'], 0)
        self.assertEqual(read_lamps(output)['pages'], [None, None])
        self.assertEqual(len(output), 40 + 2 * 16 + 4)

    def test_light_is_stored_within_the_shaders_limit(self):
        data, native = fixture_bake()
        output, _ = lamp_file(data, native, [lamp(index, (256, 128, 110), 2400, (4, 4, 4)) for index in range(3)])
        width, height, light, _ = read_lamps(output)['pages'][1]
        brightest = max(max(texel[:3]) / 255 * texel[3] / 255 * 4 for texel in unrle(light, width * height))
        self.assertAlmostEqual(brightest, LIGHT_LIMIT, delta=0.02)

    def test_the_stale_check_reads_the_sources(self):
        data, native = fixture_bake()
        output, _ = lamp_file(data, native, [], dependencies={'worlds/test/maps/test.lighting': 9})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test.lamps'
            path.write_bytes(output)
            self.assertEqual(lamp_dependencies(path), [('worlds/test/maps/test.lighting', 9)])

    def test_lamps_need_a_paired_bake(self):
        data, native = fixture_bake()
        unpaired = bytearray(data)
        struct.pack_into('<I', unpaired, 76, 0)
        with self.assertRaisesRegex(ValueError, 'paired'):
            lamp_file(bytes(unpaired), native, [])


if __name__ == '__main__':
    unittest.main()
