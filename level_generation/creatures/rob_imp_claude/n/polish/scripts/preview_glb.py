#!/usr/bin/env python3
"""Texture-only preview of a compose round without a Blender rebuild (rob_POLISH, 2026-12-11): the built runtime GLB
with its LOD0 base colour, normal and region-mask images replaced by textures/ (after gutter_fill) and each material's
openyamm_region_ramps replaced from textures/imp_ramps.json. For the viewer only; the install candidate comes from
build_runtime.sh. Usage: preview_glb.py <built glb> <out glb>"""
import json
import struct
import subprocess
import sys
from pathlib import Path

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n')
PUT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_soldier/scripts/polish_glb_images.py')
src, out = Path(sys.argv[1]), Path(sys.argv[2])
names = ['imp_basecolor', 'imp_normal_1k', 'imp_region_mask', 'imp_head_basecolor', 'imp_head_normal_1k',
         'imp_head_region_mask']
tmp = out.with_suffix('.tmp.glb')
subprocess.run([sys.executable, str(PUT), 'put', str(src), str(tmp)] + [f'{n}={N}/textures/{n}.png' for n in names],
               check=True)
raw = tmp.read_bytes()
jl = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + jl])
rest = raw[20 + jl:]
ramps = json.load(open(N / 'textures/imp_ramps.json'))
by_base = {m['base']: m['ramps']['imp_a'] for m in ramps['materials']}
for m in doc['materials']:
    if m['name'] in by_base:
        m['extras']['openyamm_region_ramps'] = by_base[m['name']]
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 20 + len(js) + len(rest)) + struct.pack('<II', len(js), 0x4E4F534A)
                + js + rest)
tmp.unlink()
print('PREVIEW', out, 'ramps', {k: len(v) for k, v in by_base.items()})
