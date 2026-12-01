#!/usr/bin/env python3
"""Mesh-space views of a model's LOD0 (bind pose) with a 0.05 grid and the base colour, for choosing add_region.py
`bounds` boxes (remake_a, 2026-12-01).

    mesh_axes.py <model.glb> <out.png> [--mesh <name>] [--px 900] [--boxes x0,y0,z0,x1,y1,z1 ...]

Three panels: side (x right, y up), front (z right, y up) and top (x right, z down); boxes are outlined in yellow."""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from xeen_tiers import read  # noqa: E402
from add_region import accessor  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb'); ap.add_argument('out'); ap.add_argument('--mesh'); ap.add_argument('--px', type=int, default=700)
    ap.add_argument('--boxes', nargs='*', default=[])
    a = ap.parse_args()
    doc, binary = read(a.glb)
    mesh = next(m for m in doc['meshes'] if (a.mesh is None and not m.get('name', '').endswith('_Shadow')) or m.get('name') == a.mesh)
    prim = mesh['primitives'][0]
    pos = accessor(doc, binary, prim['attributes']['POSITION']).astype(np.float64)
    uv = accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
    mat = doc['materials'][prim['material']]
    tex = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    view = doc['bufferViews'][doc['images'][tex]['bufferView']]
    img = np.asarray(Image.open(io.BytesIO(binary[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']])).convert('RGB'))
    h, w = img.shape[:2]
    col = img[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)]
    lo, hi = pos.min(0), pos.max(0)
    span = (hi - lo).max()
    s = a.px / span
    boxes = [np.array([float(v) for v in b.split(',')]) for b in a.boxes]
    panels = []
    for (ix, iy, flip, name) in ((0, 1, True, 'side x/y'), (2, 1, True, 'front z/y'), (0, 2, False, 'top x/z')):
        W = int((hi[ix] - lo[ix]) * s) + 80; H = int((hi[iy] - lo[iy]) * s) + 80
        im = Image.new('RGB', (W, H), (40, 40, 48)); d = ImageDraw.Draw(im)
        def P(x, y):
            px = (x - lo[ix]) * s + 40
            py = (hi[iy] - y) * s + 40 if flip else (y - lo[iy]) * s + 40
            return px, py
        g = 0.05
        for x in np.arange(np.floor(lo[ix] / g) * g, hi[ix] + g, g):
            d.line([P(x, lo[iy]), P(x, hi[iy])], fill=(70, 70, 80) if abs(x) > 1e-6 else (150, 60, 60))
            d.text((P(x, lo[iy])[0] + 1, H - 38 if flip else 2), f'{x:.2f}', fill=(150, 150, 150))
        for y in np.arange(np.floor(lo[iy] / g) * g, hi[iy] + g, g):
            d.line([P(lo[ix], y), P(hi[ix], y)], fill=(70, 70, 80) if abs(y) > 1e-6 else (150, 60, 60))
            d.text((2, P(lo[ix], y)[1]), f'{y:.2f}', fill=(150, 150, 150))
        order = np.argsort(pos[:, 3 - ix - iy] * (1 if name != 'top x/z' else -1))
        for i in order:
            x, y = P(pos[i, ix], pos[i, iy])
            d.point((x, y), fill=tuple(int(c) for c in col[i]))
        for b in boxes:
            x0, y0 = P(b[ix], b[iy]); x1, y1 = P(b[3 + ix], b[3 + iy])
            d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], outline=(255, 230, 0))
        d.text((40, 4), name, fill='white')
        panels.append(im)
    W = sum(p.width for p in panels); H = max(p.height for p in panels)
    out = Image.new('RGB', (W, H), (40, 40, 48)); x = 0
    for p in panels:
        out.paste(p, (x, 0)); x += p.width
    out.save(a.out); print('WROTE', a.out, 'bounds', lo.round(3), hi.round(3))


if __name__ == '__main__':
    main()
