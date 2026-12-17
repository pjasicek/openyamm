#!/usr/bin/env python3
"""Rise of Baa (lane L8): turn a hard add_region channel into a soft gradient along one mesh axis. add_region's
bounds select whole triangles by centroid, so a cut across long robe triangles comes out as a jagged saw edge; the
shader mixes each mask channel by its value, so a channel that fades with height draws a gradient (the Flagellant's
red robe fading into olive-yellow, Maestro xm1108).

For every mask texture (one per LOD group) the triangles of the primitives that draw it are rasterised in UV space
with the mesh coordinate interpolated per texel; the channel's texels (value > 0, as add_region wrote them) are set to
255 * smoothstep from `full` (value 255) to `none` (value 0) of that coordinate, then grown by a few texels into the
gutter so mip levels do not bleed. Texels the channel did not have stay 0.

    gradient_channel.py <in.glb> <out.glb> --channel 2 --axis 1 --full 0.55 --none 0.78"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402


def raster_coordinate(doc, binary, mats, size, axis):
    """H x W float image of the mesh coordinate `axis` interpolated over the UV triangles (NaN where none)."""
    W, H = size
    out = np.full((H, W), np.nan, np.float32)
    for mesh in doc['meshes']:
        if mesh.get('name', '').endswith('_Shadow'):
            continue
        for prim in mesh['primitives']:
            used = {prim.get('material')} | {m['material'] for m in prim.get('extensions', {}).get(
                'KHR_materials_variants', {}).get('mappings', [])}
            if not used & set(mats):
                continue
            pos = ar.accessor(doc, binary, prim['attributes']['POSITION']).astype(np.float64)
            uv = ar.accessor(doc, binary, prim['attributes']['TEXCOORD_0']).astype(np.float64)
            tri = ar.accessor(doc, binary, prim['indices']).reshape(-1, 3)
            px = uv[:, 0] * W - 0.5
            py = uv[:, 1] * H - 0.5
            val = pos[:, axis]
            for a, b, c in tri:
                x0 = int(max(np.floor(min(px[a], px[b], px[c])), 0))
                x1 = int(min(np.ceil(max(px[a], px[b], px[c])), W - 1))
                y0 = int(max(np.floor(min(py[a], py[b], py[c])), 0))
                y1 = int(min(np.ceil(max(py[a], py[b], py[c])), H - 1))
                if x1 < x0 or y1 < y0:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                d = (py[b] - py[c]) * (px[a] - px[c]) + (px[c] - px[b]) * (py[a] - py[c])
                if abs(d) < 1e-12:
                    continue
                wa = ((py[b] - py[c]) * (gx - px[c]) + (px[c] - px[b]) * (gy - py[c])) / d
                wb = ((py[c] - py[a]) * (gx - px[c]) + (px[a] - px[c]) * (gy - py[c])) / d
                wc = 1 - wa - wb
                eps = -0.02
                inside = (wa >= eps) & (wb >= eps) & (wc >= eps)
                if not inside.any():
                    continue
                out[gy[inside], gx[inside]] = (wa * val[a] + wb * val[b] + wc * val[c])[inside]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--channel', type=int, required=True)
    ap.add_argument('--axis', type=int, default=1)
    ap.add_argument('--full', type=float, required=True, help='coordinate where the channel is 255')
    ap.add_argument('--none', type=float, required=True, help='coordinate where the channel is 0')
    a = ap.parse_args()
    doc, binary = xt.read(a.src)
    groups = {}
    for mi, mat in enumerate(doc['materials']):
        ex = mat.get('extras', {})
        if 'openyamm_region_mask' in ex:
            groups.setdefault(ex['openyamm_region_mask']['index'], []).append(mi)
    for mask_tex, mats in sorted(groups.items()):
        src = doc['textures'][mask_tex]['source']
        img = Image.open(io.BytesIO(ar.image_bytes(doc, binary, src))).convert('RGBA')
        arr = np.asarray(img).copy()
        coord = raster_coordinate(doc, binary, mats, img.size, a.axis)
        known = ~np.isnan(coord)
        # fill the gutter with the nearest known coordinate (a few dilation passes of the mean of known neighbours)
        for _ in range(6):
            c = np.where(known, coord, 0.0)
            k = known.astype(np.float32)
            cs = ndimage.uniform_filter(c, 3)
            ks = ndimage.uniform_filter(k, 3)
            grow = ~known & (ks > 0)
            coord = np.where(grow, cs / np.maximum(ks, 1e-6), coord)
            known = known | grow
        t = np.clip((coord - a.none) / (a.full - a.none), 0, 1)
        t = t * t * (3 - 2 * t)
        t = np.where(known, t, 1.0)
        ch = arr[..., a.channel].astype(np.float32)
        had = ch > 0
        arr[..., a.channel] = np.where(had, np.round(ch * t), 0).astype(np.uint8)
        out = io.BytesIO()
        Image.fromarray(arr, 'RGBA').save(out, 'PNG', optimize=True)
        binary = ar.replace_image(doc, binary, src, out.getvalue())
        print(f'mask texture {mask_tex}: channel {a.channel} graded over {had.sum()} texels '
              f'({(had & (t > 0.02) & (t < 0.98)).sum()} in the fade)')
    xt.write(a.dst, doc, binary)
    print('WROTE', a.dst)


if __name__ == '__main__':
    main()
