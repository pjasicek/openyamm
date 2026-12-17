#!/usr/bin/env python3
"""rob_djinn: redraw the vest channel (add_region's channel 3, whose triangle-centroid boxes leave saw edges on the
MM6 djinn's long torso triangles) as a smooth function of the bind-pose mesh position, inside the skin channel 0:

    vest = up(y; bottom..bottom+fade) * down(y; neck-fade..neck) * down(|x|; arm-fade..arm) * (1 - front opening)
    front opening = up(z; front_z0..front_z1) * down(|x|; half..half+fade), half = half_open + v_slope * (y - bottom)

(up/down = smoothstep). Every mask texture (one per LOD group) is rasterised in UV space with x, y, z interpolated
per texel (rise_of_baa/scripts/gradient_channel.py's raster, imported read only), the gutters filled from the nearest
texel, and the channel set to 255 * vest * channel0/255. The ramps add_region fitted for the channel stay.

    vest_channel.py <in.glb> <out.glb> [--channel 3] [--bottom 1.37] [--neck 1.72] [--arm 0.25] [--half-open 0.05]
                    [--front-z -0.06,0.0] [--fade 0.04] [--v-slope 0.0]"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'xeen_tiers_claude'))
sys.path.insert(0, str(CREATURES / 'rise_of_baa/scripts'))
import add_region as ar  # noqa: E402
import gradient_channel as gc  # noqa: E402
import xeen_tiers as xt  # noqa: E402


def fill(coord):
    known = ~np.isnan(coord)
    for _ in range(8):
        c = np.where(known, coord, 0.0)
        k = known.astype(np.float32)
        cs = ndimage.uniform_filter(c, 3)
        ks = ndimage.uniform_filter(k, 3)
        grow = ~known & (ks > 0)
        coord = np.where(grow, cs / np.maximum(ks, 1e-6), coord)
        known = known | grow
    return coord, known


def up(v, lo, hi):
    t = np.clip((v - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--channel', type=int, default=3)
    ap.add_argument('--bottom', type=float, default=1.37)
    ap.add_argument('--neck', type=float, default=1.72)
    ap.add_argument('--arm', type=float, default=0.25)
    ap.add_argument('--half-open', type=float, default=0.05)
    ap.add_argument('--front-z', default='-0.06,0.0')
    ap.add_argument('--fade', type=float, default=0.04)
    ap.add_argument('--v-slope', type=float, default=0.0,
                    help='the opening widens by this much per metre above --bottom (a V neck)')
    a = ap.parse_args()
    z0, z1 = (float(v) for v in a.front_z.split(','))
    f = a.fade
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
        x, kx = fill(gc.raster_coordinate(doc, binary, mats, img.size, 0))
        y, _ = fill(gc.raster_coordinate(doc, binary, mats, img.size, 1))
        z, _ = fill(gc.raster_coordinate(doc, binary, mats, img.size, 2))
        x, y, z = (np.nan_to_num(v, nan=-9.0) for v in (x, y, z))
        ax = np.abs(x)
        half = a.half_open + a.v_slope * np.clip(y - a.bottom, 0, None)
        opening = up(z, z0, z1) * (1 - up(ax, half, half + f))
        vest = up(y, a.bottom, a.bottom + f) * (1 - up(y, a.neck - f, a.neck)) * (1 - up(ax, a.arm - f, a.arm)) \
            * (1 - opening)
        vest = np.where(kx, vest, 0.0)
        skin = arr[..., 0].astype(np.float32) / 255
        arr[..., a.channel] = np.round(255 * vest * skin).astype(np.uint8)
        out = io.BytesIO()
        Image.fromarray(arr, 'RGBA').save(out, 'PNG', optimize=True)
        binary = ar.replace_image(doc, binary, src, out.getvalue())
        print(f'mask texture {mask_tex}: channel {a.channel} redrawn, {(arr[..., a.channel] > 127).mean() * 100:.1f} % '
              f'of the texture above half')
    xt.write(a.dst, doc, binary)
    print('WROTE', a.dst)


if __name__ == '__main__':
    main()
