"""Exercise emissive masks through the far LOD unwrap, transfer and material application commands."""

import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PYTHON = Path(os.environ.get('LOD_REPAIR_PYTHON', HERE.parent / 'venv/bin/python'))
sys.path.insert(0, str(HERE.parents[3] / 'tools'))
from build_actor_lods import append_accessor, read_glb, write_glb


def make_fixture(path):
    doc = {
        'asset': {'version': '2.0'},
        'buffers': [{'byteLength': 0}],
        'bufferViews': [],
        'accessors': [],
        'meshes': [],
        'nodes': [{'name': 'Hull', 'mesh': 0}],
        'scene': 0,
        'scenes': [{'nodes': [0]}],
        'images': [],
        'textures': [],
        'extensionsUsed': ['KHR_materials_variants'],
        'extensions': {
            'KHR_materials_variants': {'variants': [{'name': n} for n in ['amber', 'green', 'plain']]}
        },
    }
    blob = bytearray()
    for left, right in [((244, 32, 8), (0, 0, 0)), ((17, 231, 40), (43, 0, 225))]:
        png = io.BytesIO()
        pixels = np.empty((16, 16, 3), np.uint8)
        pixels[:, :8] = left
        pixels[:, 8:] = right
        Image.fromarray(pixels).save(png, format='PNG')
        content = png.getvalue()
        blob.extend(b'\0' * (-len(blob) % 4))
        view = len(doc['bufferViews'])
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(content)})
        blob.extend(content)
        doc['images'].append({'bufferView': view, 'mimeType': 'image/png'})
        doc['textures'].append({'source': len(doc['images']) - 1})
    doc['materials'] = [
        {
            'name': 'Lamp',
            'emissiveTexture': {'index': 0},
            'emissiveFactor': [1, 0.3, 0.1],
            'extras': {'openyamm_pulse': [0.4, 2]},
        },
        {'name': 'Amber', 'emissiveTexture': {'index': 0}, 'emissiveFactor': [0.7, 0.3, 0.03]},
        {'name': 'Green', 'emissiveTexture': {'index': 1}, 'emissiveFactor': [0.1, 0.9, 0.3]},
        {'name': 'Plain', 'emissiveFactor': [0.2, 0.1, 0.1]},
        {'name': 'OtherBody_LOD2'},
    ]

    def accessor(data, kind, component):
        meta = {'componentType': component, 'count': len(data), 'type': kind}
        if kind == 'VEC3':
            meta.update(min=data.min(0).tolist(), max=data.max(0).tolist())
        return append_accessor(doc, blob, meta, data.tobytes())

    # One plate, with a central vertex at the near level and two triangles at the far level.
    uv = np.array([[0, 0], [1, 0], [0, 1], [1, 1], [0.5, 0.5], [0.5, 0]], np.float32)
    points = np.column_stack((uv, np.zeros(len(uv)))).astype(np.float32)
    normals = np.tile(np.array([0, 0, 1], np.float32), (len(uv), 1))
    weights = np.tile(np.array([1, 0, 0, 0], np.float32), (len(uv), 1))
    attributes = {
        'POSITION': accessor(points, 'VEC3', 5126),
        'NORMAL': accessor(normals, 'VEC3', 5126),
        'TEXCOORD_0': accessor(uv, 'VEC2', 5126),
        'JOINTS_0': accessor(np.zeros((len(uv), 4), np.uint16), 'VEC4', 5123),
        'WEIGHTS_0': accessor(weights, 'VEC4', 5126),
    }
    doc['skins'] = [{'joints': [1]}]
    doc['nodes'][0]['skin'] = 0
    doc['nodes'].append({'name': 'Root'})
    doc['scenes'][0]['nodes'].append(1)
    faces = [
        [(0, 1, 4), (1, 3, 4), (3, 2, 4), (2, 0, 4)],
        [(0, 5, 2), (5, 3, 2), (5, 1, 3)],
        [(0, 1, 2), (1, 3, 2)],
    ]
    for level, triangles in enumerate(faces):
        indices = accessor(np.array(triangles, np.uint16).ravel(), 'SCALAR', 5123)
        primitives = []
        for material, variants in [(0, [1, 2, 3]), (3, [2]), (3, [])]:
            prim = {'attributes': attributes, 'indices': indices, 'material': material}
            if variants:
                mapping = [{'variants': [i], 'material': v} for i, v in enumerate(variants)]
                prim['extensions'] = {'KHR_materials_variants': {'mappings': mapping}}
            primitives.append(prim)
        doc['meshes'].append({'name': f'Hull_{level}', 'primitives': primitives})
    doc['meshes'][0]['extras'] = {'openyamm_lods': [1, 2]}
    write_glb(path, doc, blob)
    return np.array(faces[-1]), uv


@unittest.skipUnless(PYTHON.is_file(), 'the documented LOD-repair Python environment is required')
class EmissiveTransfer(unittest.TestCase):
    def test_selected_body_or_variant_already_baked(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            source = directory / 'source.glb'
            make_fixture(source)
            doc, binary = read_glb(source)
            for conflict in ('Lamp_LOD2', 'Green_LOD2'):
                with self.subTest(conflict=conflict):
                    doc['materials'][-1]['name'] = conflict
                    write_glb(source, doc, bytearray(binary))
                    result = subprocess.run([PYTHON, HERE / 'apply_bake.py', source, 'Hull', directory,
                                             directory / 'baked.glb', '2'], capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('Hull already has baked LOD materials', result.stderr)

    def test_far_uvs_keep_default_variant_and_factor_only_lights(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            source = directory / 'source.glb'
            out = directory / 'baked.glb'
            bake = directory / 'uv'
            faces, uv = make_fixture(source)

            def run(script, *args):
                subprocess.run(
                    [PYTHON, HERE / script, *[str(a) for a in args]],
                    check=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                )

            run('unwrap_lods.py', source, 'Hull', bake, '2:64')
            path = bake / 'lod2.npz'
            data = dict(np.load(path))
            self.assertEqual(set(data), {'p0_uv', 'p0_size', 'p1_uv', 'p1_size'})
            # A mirrored layout gives the two old source colours unambiguous, opposite locations in the new atlas.
            uv[:, 0] = 1 - uv[:, 0]
            for i in (0, 1):
                data[f'p{i}_uv'] = uv[faces]
            np.savez(path, **data)
            run('transfer_textures.py', source, 'Hull', bake, '2')
            run('apply_bake.py', source, 'Hull', bake, out, '2')
            refilled = directory / 'refilled.glb'
            run('fix_variant_maps.py', out, refilled, '--all', '--param', source)
            # Held items have the same LOD chain and material contract without an armature.
            static = directory / 'item.glb'
            doc, binary = read_glb(out)
            doc.pop('skins')
            doc['nodes'][0].pop('skin')
            for mesh in doc['meshes']:
                for primitive in mesh['primitives']:
                    primitive['attributes'].pop('JOINTS_0')
                    primitive['attributes'].pop('WEIGHTS_0')
            write_glb(static, doc, bytearray(binary))
            item = directory / 'refilled_item.glb'
            run('fix_variant_maps.py', static, item, '--all', '--levels', '2', '--param', source)
            for candidate in (out, refilled, item):
                with self.subTest(candidate=candidate.name):
                    doc, binary = read_glb(candidate)
                    near = doc['meshes'][0]['primitives']
                    far = doc['meshes'][2]['primitives']

                    def mat(p, variant=None):
                        if variant is None:
                            return doc['materials'][p['material']]
                        mappings = p['extensions']['KHR_materials_variants']['mappings']
                        return doc['materials'][next(m['material'] for m in mappings if variant in m['variants'])]

                    def paint(material):
                        texture = doc['textures'][material['emissiveTexture']['index']]
                        image = doc['images'][texture['source']]
                        v = doc['bufferViews'][image['bufferView']]
                        offset = v.get('byteOffset', 0)
                        return np.asarray(
                            Image.open(io.BytesIO(binary[offset : offset + v['byteLength']])).convert('RGB')
                        )

                    before = paint(mat(near[0]))
                    after = paint(mat(far[0]))
                    green = paint(mat(far[0], 1))
                    self.assertEqual(after.shape, (64, 64, 3))
                    np.testing.assert_array_equal(after[32, 48], before[8, 4])
                    np.testing.assert_array_equal(after[32, 16], before[8, 12])
                    np.testing.assert_array_equal(green[32, 48], [17, 231, 40])
                    np.testing.assert_array_equal(green[32, 16], [43, 0, 225])
                    np.testing.assert_array_equal(paint(mat(far[1], 0)), green)
                    self.assertEqual(mat(far[0])['emissiveTexture'], mat(far[0], 0)['emissiveTexture'])
                    self.assertEqual(mat(far[0])['extras'], mat(near[0])['extras'])
                    self.assertEqual(mat(far[0], 0)['emissiveFactor'], mat(near[0], 0)['emissiveFactor'])
                    self.assertNotIn('emissiveTexture', mat(far[0], 2))
                    self.assertNotIn('emissiveTexture', mat(far[1]))
                    self.assertEqual(mat(far[2]), mat(near[2]))


if __name__ == '__main__':
    unittest.main()
