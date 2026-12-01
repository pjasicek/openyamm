#!/usr/bin/env python3
"""Texture-guard images for mpqem.py from the installed GLB's LOD0 material (one shared set; the tiers are ramps over
the base colour's luminance per region of the RGBA region mask, so base colour + mask decide every tier's colour):
work/tex_<material>_A.png = base colour, _B.png = region mask RGB, _M.png = region mask alpha (grey).
Usage: tex_extract.py <glb> <node>"""
import io
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
import bglbio as gb  # noqa: E402
doc, b = gb.read(sys.argv[1])
node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)


def image(tex):
    im = doc['images'][doc['textures'][tex]['source']]; v = doc['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0)
    return Image.open(io.BytesIO(b[o:o + v['byteLength']]))


for p in doc['meshes'][node['mesh']]['primitives']:
    m = doc['materials'][p['material']]
    base = image(m['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB')
    mask = image(m['extras']['openyamm_region_mask']['index']).convert('RGBA')
    assert base.size == mask.size, (base.size, mask.size)
    a = np.asarray(mask)
    base.save(HERE / 'work' / f"tex_{m['name']}_A.png")
    Image.fromarray(a[..., :3]).save(HERE / 'work' / f"tex_{m['name']}_B.png")
    Image.fromarray(np.repeat(a[..., 3:], 3, 2)).save(HERE / 'work' / f"tex_{m['name']}_M.png")
    print('TEX', m['name'], base.size, 'mask channels in use', [int((a[..., k] > 127).sum()) for k in range(4)])
