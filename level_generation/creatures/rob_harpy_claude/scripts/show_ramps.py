"""Print a GLB's region ramps (sRGB hex, 16 stops) for the materials of the given skins (LOD0 material only). Read only.

    show_ramps.py <model.glb> <skin> [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402


def hexs(c):
    c = np.clip(np.asarray(c), 0, 1)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return ''.join(f'{int(round(x * 255)):02x}' for x in s)


doc, binary = xt.read(sys.argv[1])
names = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
prim = doc['meshes'][0]['primitives'][0]
for m in prim['extensions']['KHR_materials_variants']['mappings']:
    skins = [names[i] for i in m['variants']]
    if not set(skins) & set(sys.argv[2:]):
        continue
    mat = doc['materials'][m['material']]
    print(skins, mat['name'])
    for i, r in enumerate(mat['extras']['openyamm_region_ramps']):
        print(f'  ch{i} range {[round(x, 3) for x in r["range"]]}: ' + ' '.join(hexs(c) for c in r['colors']))
