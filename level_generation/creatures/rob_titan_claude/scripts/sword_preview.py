"""Offline preview of the titan sword's emission (the review viewer draws the body only): the LOD0 sword from the front
and the side, base model beside rob_titan_sword, then rob_titan_sword on a dark ground with a blurred halo standing in
for bloom. Shaded colour + emissiveFactor x emissiveTexture (unlit), as the engine adds it. Read only.

    sword_preview.py <base sword.glb> <emissive sword.glb> <out.png> [--size 360]"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

XT = Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'
sys.path.insert(0, str(XT))
sys.path.insert(0, str(XT.parent / 'claude_shared'))
import add_region as ar  # noqa: E402
import preview_tiers as pt  # noqa: E402
import xeen_tiers as xt  # noqa: E402


def load(path):
    doc, binary = xt.read(path)
    prim = doc['meshes'][0]['primitives'][0]
    pos = ar.accessor(doc, binary, prim['attributes']['POSITION'])
    uv = ar.accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
    nrm = ar.accessor(doc, binary, prim['attributes']['NORMAL'])
    idx = ar.accessor(doc, binary, prim['indices']).reshape(-1, 3)
    mat = doc['materials'][prim['material']]

    def tex(info):
        data = ar.image_bytes(doc, binary, doc['textures'][info['index']]['source'])
        return (np.asarray(Image.open(io.BytesIO(data)).convert('RGB'), np.float64) / 255) ** 2.2

    base = tex(mat['pbrMetallicRoughness']['baseColorTexture'])
    emis = np.zeros_like(base)
    if 'emissiveTexture' in mat:
        e = tex(mat['emissiveTexture'])
        if e.shape != base.shape:
            small = Image.fromarray((e ** (1 / 2.2) * 255).astype(np.uint8))
            e = (np.asarray(small.resize((base.shape[1], base.shape[0])), np.float64) / 255) ** 2.2
        emis = e * np.array(mat.get('emissiveFactor', [0, 0, 0]))
    return pos[idx], uv[idx], nrm[idx], base, emis


def draw(path, view, size, ground):
    tris, uvs, nrms, base, emis = load(path)
    texids = np.zeros(len(tris), int)
    shaded, cover = pt.render(tris, uvs, nrms, texids, [base], view, size)
    flat, _ = pt.render(tris, uvs, np.zeros_like(nrms), texids, [emis], view, size)
    glow = flat / 0.45                                  # zero normals: the raster's constant 0.45 shade
    rgb = np.where(cover[..., None], shaded + glow, ground)
    img = np.clip(rgb, 0, 1) ** (1 / 2.2)
    return img, glow


ap = argparse.ArgumentParser()
ap.add_argument('base')
ap.add_argument('emissive')
ap.add_argument('out')
ap.add_argument('--size', type=int, default=360)
a = ap.parse_args()
S = a.size
grey = np.array([0.1, 0.1, 0.11])
dark = np.array([0.004, 0.004, 0.006])
cells = []
for label, path, ground in (('base mm7_m414_sword', a.base, grey), ('rob_titan_sword', a.emissive, grey),
                            ('rob_titan_sword, dark, halo', a.emissive, dark)):
    for view in ('front', 'right'):
        img, glow = draw(path, view, S, ground)
        if ground is dark:
            halo = Image.fromarray((np.clip(glow, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(S / 40))
            img = np.clip(img + 0.8 * np.asarray(halo, np.float64) / 255, 0, 1)
        cells.append((f'{label} {view}', Image.fromarray((img * 255).astype(np.uint8))))
sheet = Image.new('RGB', (len(cells) * (S + 6), S + 22), (40, 40, 44))
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(cells):
    sheet.paste(im, (i * (S + 6), 22))
    d.text((i * (S + 6) + 4, 4), label, fill=(255, 255, 200))
sheet.save(a.out)
print('WROTE', a.out, sheet.size)
