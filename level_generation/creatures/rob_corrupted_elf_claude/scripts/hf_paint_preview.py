"""Head-fix lane: the new head (and tier A's hair) textured with a paint on hf_uv.py's layouts, numpy rendered, soft
light: a quick look at a Meshy return (--quad: A's 4K paint holds the head top-left, the hair top-right) or at the
composed 1K maps. Usage: hf_paint_preview.py <out png> <head_w npz> <uv_head npz> <head png> [--quad]
[--hair <hairears_w npz> <uv_hair npz> <hair png>] [--views 40,0,-40,90,180] [--res 700] [--span 0.34]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_raster as HR  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('head')
ap.add_argument('uvh')
ap.add_argument('tex')
ap.add_argument('--quad', action='store_true')
ap.add_argument('--hair', nargs=3)
ap.add_argument('--views', default='40,0,-40,90,180')
ap.add_argument('--res', type=int, default=700)
ap.add_argument('--span', type=float, default=0.34)
a = ap.parse_args()


def item(mesh, uvf, tex, off):
    z = np.load(mesh)
    P, T = z['P'].astype(float), z['T'].astype(int)
    N = HR.vertex_normals(P, T)
    uv = np.load(uvf)['uv'].astype(float).reshape(-1, 2)
    if a.quad:
        uv = uv * 0.5 + np.array(off)
    return {'P': P[T.reshape(-1)], 'N': N[T.reshape(-1)], 'T': np.arange(len(T) * 3).reshape(-1, 3), 'UV': uv,
            'tex': tex}


tex = np.asarray(Image.open(a.tex).convert('RGB'), np.float32)
items = [item(a.head, a.uvh, tex, (0, 0))]
if a.hair:
    htex = tex if a.quad else np.asarray(Image.open(a.hair[2]).convert('RGB'), np.float32)
    items.append(item(a.hair[0], a.hair[1], htex, (0.5, 0)))
tiles = [HR.render(items, float(v), a.res, a.span, (-0.007, 1.455, 0.02), light=(-0.25, 0.45, 0.85), amb=0.6,
                   key=0.45) for v in a.views.split(',')]
Image.fromarray(np.concatenate(tiles, 1)).save(a.out)
print('WROTE', a.out)
