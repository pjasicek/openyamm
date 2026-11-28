"""Collapse the live vent's four meshes and cool its painted stone and bone."""

import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
from normal_map_convention import read_glb, write_glb


def collapse(points):
    # glTF is Y-up. The centre sinks further than the rim, and each broken horn leans outwards.
    x, y, z = points.T
    radius_squared = (x * x + z * z) / 4.0
    compression = 0.19 + 0.46 * radius_squared / (radius_squared + 0.55)
    lean = (y / 1.5) ** 2
    return np.column_stack((x * (1 + 0.22 * lean) + 0.13 * lean,
                            y * compression, z * (1 + 0.22 * lean) - 0.09 * lean))


def cold_stone(pixels):
    original = np.asarray(pixels.convert('RGB'), dtype=np.float32)
    luma = original @ [0.2126, 0.7152, 0.0722]
    # Retain the donor's cracks and soot grain. Pale bone and orange seams cool to charcoal grey.
    colour = original * 0.12 + luma[..., None] * [0.24, 0.25, 0.27] + [9, 9, 11]
    encoded = io.BytesIO()
    Image.fromarray(np.rint(colour).clip(0, 255).astype(np.uint8)).save(encoded, format='PNG')
    return encoded.getvalue()


def write_collapsed_vent(source, destination):
    doc, binary = read_glb(source.read_bytes())
    views = [bytearray(binary[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
             for v in doc['bufferViews']]

    def vectors(index):
        accessor = doc['accessors'][index]
        assert accessor['type'] == 'VEC3' and accessor['componentType'] == 5126
        view = doc['bufferViews'][accessor['bufferView']]
        return np.ndarray((accessor['count'], 3), dtype='<f4', buffer=views[accessor['bufferView']],
                          offset=accessor.get('byteOffset', 0), strides=(view.get('byteStride', 12), 4))

    for mesh in doc['meshes']:
        for primitive in mesh['primitives']:
            attrs = primitive['attributes']
            position, normal = vectors(attrs['POSITION']), vectors(attrs['NORMAL'])
            before = position.astype(np.float64)
            # Apply the local inverse-transpose to the original smooth and split normals at every LOD.
            epsilon = 1e-4
            directions = np.eye(3) * epsilon
            differential = np.stack([(collapse(before + d) - collapse(before - d)) / (2 * epsilon)
                                     for d in directions], axis=1)
            tilted = np.linalg.solve(differential, normal.astype(np.float64)[..., None])[..., 0]
            normal[:] = tilted / np.linalg.norm(tilted, axis=1)[:, None]
            position[:] = collapse(before)
            accessor = doc['accessors'][attrs['POSITION']]
            accessor.update(min=position.min(axis=0).tolist(), max=position.max(axis=0).tolist())
    material, = doc['materials']
    material['name'] = 'Cold vent ash'
    material.pop('emissiveTexture')
    material.pop('emissiveFactor')
    material.pop('extensions', None)
    material.get('extras', {}).pop('openyamm_pulse', None)
    doc['extensionsUsed'] = [key for key in doc.get('extensionsUsed', []) if key != 'KHR_materials_emissive_strength']
    pbr = material['pbrMetallicRoughness']
    image = doc['images'][doc['textures'][pbr['baseColorTexture']['index']]['source']]
    index = image['bufferView']
    with Image.open(io.BytesIO(views[index])) as pixels:
        views[index] = cold_stone(pixels)
    image['name'] = 'Cooled vent stone'
    doc['nodes'][0]['name'] = 'hh_imp_vent_dead'
    destination.write_bytes(write_glb(doc, views))


def repair_distance_meshes():
    repair = REPO / 'level_generation/creatures/lod_repair_claude'
    slot = REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'
    python = repair / 'venv/bin/python'
    target = KIT / 'export/hh_imp_vent_dead.glb'
    work = KIT / 'work/hh_imp_vent'
    source = work / 'collapsed_near.glb'
    write_collapsed_vent(KIT / 'export/hh_imp_vent.glb', source)
    # The flattened rim needs an intermediate near mesh. Its texture must follow the collapsed mesh's charting.
    built, bake, near = work / 'spent_lod1_geometry.glb', work / 'spent_lod1_maps', work / 'spent_lod1.glb'
    for script, args in [('build_lods.py', [source, target.stem, built, '1:0.78']),
                         ('unwrap_lods.py', [built, target.stem, bake, '1:1024']),
                         ('transfer_textures.py', [built, target.stem, bake, '1']),
                         ('apply_bake.py', [built, target.stem, bake, near, '1'])]:
        subprocess.run([slot, '8', python, repair / 'scripts' / script, *args], check=True)
    subprocess.run([slot, '16', sys.executable, repair / 'scripts/repair.py', '--world', 'hesper',
                    '--source', near, '--node', target.stem,
                    '--ladder', '0.57/0.34,c0.62/0.40,0.66/0.44,c0.69/0.48', target.stem],
                   env={**os.environ, 'LOD_REPAIR_RUN': 'hesper_hive',
                        'LOD_REPAIR_PYTHON': str(python)}, check=True)
    result_dir = repair / 'work/hesper_hive' / target.stem
    result = json.loads((result_dir / 'result.json').read_text())
    if not result['accepted']:
        raise ValueError('The collapsed vent failed its distance checks')
    shutil.copy2(result_dir / (result['chosen'] + '.glb'), target)


if __name__ == '__main__':
    if sys.argv[1:] == ['--repair']:
        repair_distance_meshes()
    else:
        write_collapsed_vent(Path(sys.argv[1]), Path(sys.argv[2]))
