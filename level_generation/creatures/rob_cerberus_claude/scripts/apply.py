"""rob_cerberus candidate from the base copy (base/hh_cerberus.glb, Hesper's install; never written): the new LOD0 maps,
gutter-filled last on the Cerberus' own UVs (gutter_fill.py --material CerbHide_CERBERUS), the new region ramps, the
eyes-only emission mask, dim red emission and a dimmer maw, and the skins renamed rob_cerberus_a/_b/_c (from
cerberus, three_jaws, crown_cerberus: Maestro drew one set for 682-684, so the three share the new ramps and glow).
Mesh, skin, clips, sockets, LOD lists and node names are the base's. The far LODs keep the base's own maps here;
repair.py and fix_variant_maps.py re-transfer them afterwards (work/run_lod_repair.sh).

Usage: apply.py <out glb>"""
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

from glb import Glb

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
GF = HERE.parent / 'claude_shared' / 'gutter_fill.py'
BASE = HERE / 'base' / 'hh_cerberus.glb'
EYE_GLOW = [0.55, 0.05, 0.03]      # was gold [1.0, 0.87, 0.53] (purple on Three-Jaws); the pulse is kept
MAW_GLOW = [0.32, 0.035, 0.02]     # was [1.0, 0.16, 0.01]: dim dark red inside the jaws
RENAME = {'cerberus': 'rob_cerberus_a', 'three_jaws': 'rob_cerberus_b', 'crown_cerberus': 'rob_cerberus_c'}

finals = {'basecolor': 'cerb_raw_graded.png', 'normal': 'cerb_normal_1k.png', 'metal_rough': 'cerb_metal_rough_1k.png',
          'region_mask': 'cerb_region_mask.png', 'emission': 'cerb_emission_mask.png'}
outs = {}
for kind, name in finals.items():
    dst = T / f'cerb_final_{kind}.png'
    shutil.copyfile(T / name, dst)
    outs[kind] = dst
subprocess.run([sys.executable, str(GF), str(BASE), *map(str, outs.values()), '--material', 'CerbHide_CERBERUS',
                '--in-place'], check=True)

g = Glb(BASE)
d = g.doc
by_name = {im.get('name'): i for i, im in enumerate(d['images'])}


def png(path):
    buf = io.BytesIO()
    Image.open(path).save(buf, 'PNG', optimize=True)
    return buf.getvalue()


g.set_image(by_name['hound_basecolor_graded'], png(outs['basecolor']), 'rob_cerberus_basecolor')
g.set_image(by_name['hound_normal_1k'], png(outs['normal']), 'rob_cerberus_normal')
g.set_image(by_name['hound_mr_1k'], png(outs['metal_rough']), 'rob_cerberus_metal_rough')
g.set_image(by_name['hound_region_mask'], png(outs['region_mask']), 'rob_cerberus_region_mask')
for i, im in enumerate(d['images']):
    if im.get('name') == 'hound_emission_mask_emission':
        g.set_image(i, png(outs['emission']), 'rob_cerberus_emission')

ramps = json.load(open(T / 'cerb_ramps.json'))['ramps']
for m in d['materials']:
    if m['name'] == 'MawGlow':
        m['emissiveFactor'] = MAW_GLOW
        continue
    if m['name'].startswith('CerbHide_'):
        m['extras']['openyamm_region_ramps'] = ramps
        if 'emissiveFactor' in m:
            m['emissiveFactor'] = EYE_GLOW
for v in d['extensions']['KHR_materials_variants']['variants']:
    v['name'] = RENAME[v['name']]
g.save(sys.argv[1])
print('WROTE', sys.argv[1], [v['name'] for v in d['extensions']['KHR_materials_variants']['variants']])
