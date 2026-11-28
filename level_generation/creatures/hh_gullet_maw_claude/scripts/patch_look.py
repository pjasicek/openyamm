#!/usr/bin/env python3
"""Look tuning on the finished GLBs without rebuilding the LODs (every LOD copy carries its LOD0 material's extras):
the Maw's region ramps from textures/maw_ramps.json (variant by material name: *_MAW* boss, *_B* gorged) and its
throat emission factor; the Ganglion's flesh darkened through baseColorFactor and its knot glow toned down from the
first in-game capture (white-pink, blown out in daylight).  patch_look.py maw|ganglion <in.glb> <out.glb>"""
import json
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[2] / 'tools'))
from build_actor_lods import read_glb, write_glb

model, src, dst = sys.argv[1:4]
doc, raw = read_glb(Path(src))
if model == 'maw':
    ramps = json.loads((P / 'textures/maw_ramps.json').read_text())['materials'][0]['ramps']
    for m in doc['materials']:
        ex = m.setdefault('extras', {})
        if 'openyamm_region_ramps' in ex:
            ex['openyamm_region_ramps'] = ramps['hh_gullet_maw' if '_MAW' in m['name'] else 'hh_gullet_maw_b']
        if m['name'].startswith('Maw') and 'emissiveFactor' in m:
            m['emissiveFactor'] = [1.0, 0.24, 0.06]
else:
    for m in doc['materials']:
        pbr = m.setdefault('pbrMetallicRoughness', {})
        if m['name'].startswith('Ganglion'):
            pbr['baseColorFactor'] = [0.66, 0.6, 0.64, 1.0]
            m['emissiveFactor'] = [0.62, 0.12, 0.95]
        elif m['name'].startswith('DeadKnot'):
            pbr['baseColorFactor'] = [0.3, 0.2, 0.27, 1.0]
write_glb(Path(dst), doc, bytearray(raw))
print('patched', dst)
