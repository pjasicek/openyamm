#!/usr/bin/env python3
"""Texture-guard images for mpqem.py from the installed GLB (bytes as installed): work/tex_<material>_<A|B|C>.png for every
LOD0 primitive's default material. Every tier shares one base colour under a region mask with ramps, so the guard is
A = the region mask, B = the shared base colour, C = the metal/roughness map. Imp copy (mm9_imp_reduce_claude), generic."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE / 'scripts'))
import bglbio as gb  # noqa: E402
from cfg import NODE, SRC  # noqa: E402
doc, b = gb.read(SRC)


def image(tex_index):
    im = doc['images'][doc['textures'][tex_index]['source']]; v = doc['bufferViews'][im['bufferView']]
    o = v.get('byteOffset', 0); return b[o:o + v['byteLength']]


node = next(n for n in doc['nodes'] if n.get('name') == NODE and 'mesh' in n)
for p in doc['meshes'][node['mesh']]['primitives']:
    m = doc['materials'][p['material']]; base = m['name']
    out = {'A': image(m['extras']['openyamm_region_mask']['index']),
           'B': image(m['pbrMetallicRoughness']['baseColorTexture']['index']),
           'C': image(m['pbrMetallicRoughness']['metallicRoughnessTexture']['index'])}
    for t, data in out.items():
        (HERE / 'work' / f'tex_{base}_{t}.png').write_bytes(data); print('TEX', base, t, len(data))
