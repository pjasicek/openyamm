"""Forearm sweep (rob_fix_fa, 2026-12-12): paint a base model's forearm cuff (bracer geometry left in the mesh and
painted as skin or cloth) as a real bracer, on the LOD0 base colour (and optionally metal/rough) of a GLB.

The region is found by rest-pose position: the LOD0 body primitive's triangles whose three vertices are weighted
mostly to that side's arm chain are rasterised into the map's UV space with their rest position; a texel belongs to
the bracer when its position along the elbow -> wrist axis lies in [t0, t1] (fractions of the forearm length; the
cuff's rims, read from the clay shots and `--rings`) and its distance from the axis is at least rmin cm. Shading keeps
the paint's detail: new = colour x (luma / median luma of the region) ** gamma, clipped. Optional trim bands of
`trim` cm at both rims take the trim colour (same detail rule). A one-texel feather blends the region's outline.
Colours: `r,g,b` (0-255) or `sample:x0,y0,z0,x1,y1,z1` (the median colour of texels whose rest position lies in that
box, e.g. the capelet's gold), so the bracer takes a colour already on the model.

Usage: bracer_paint.py <glb> <basecolor png in> <basecolor png out> <overlay png> --side R,L --t0 0.70 --t1 0.95
         [--rmin 0] [--colour r,g,b | sample:box] [--trim 0.5 --trim-colour ...] [--gamma 1.0]
         [--mr-in png --mr-out png --metal 0..1 --rough 0..1] [--prim 0] [--rings]
`--rings` prints the arm's vertex rings (1 % stations: count, median and max radius) and exits."""
import argparse
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402

LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def parse_colour(spec, img, pos):
    if spec.startswith('sample:'):
        b = np.array([float(v) for v in spec[7:].split(',')])
        lo, hi = np.minimum(b[:3], b[3:]), np.maximum(b[:3], b[3:])
        ok = np.isfinite(pos[..., 0]) & np.all((pos >= lo) & (pos <= hi), axis=-1)
        assert ok.sum() > 50, ('sample box holds too few texels', int(ok.sum()))
        return np.median(img[ok], 0), int(ok.sum())
    return np.array([float(v) for v in spec.split(',')], np.float32) / 255, 0


def raster(G, prim, size, tri_sel):
    """Rest position per texel (NaN outside), for the triangles in tri_sel of the primitive."""
    P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
    UV = G.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64)
    T = G.accessor(prim['indices']).reshape(-1, 3)[tri_sel]
    pos = np.full((size, size, 3), np.nan, np.float32)
    px = UV * size - 0.5
    for t in T:
        a, b, c = px[t]
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0])))
        y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size - 1), min(y1, size - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12:
            continue
        l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
        l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
        l2 = 1 - l0 - l1
        m = (l0 >= -0.03) & (l1 >= -0.03) & (l2 >= -0.03)
        pos[ys[m], xs[m]] = l0[m, None] * P[t[0]] + l1[m, None] * P[t[1]] + l2[m, None] * P[t[2]]
    return pos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('bc_in', nargs='?')
    ap.add_argument('bc_out', nargs='?')
    ap.add_argument('overlay', nargs='?')
    ap.add_argument('--side', default='R,L')
    ap.add_argument('--t0', type=float, default=0.7)
    ap.add_argument('--t1', type=float, default=0.95)
    ap.add_argument('--rmin', type=float, default=0.0)
    ap.add_argument('--colour', default='110,72,40')
    ap.add_argument('--trim', type=float, default=0.0)
    ap.add_argument('--trim-colour', default=None)
    ap.add_argument('--gamma', type=float, default=1.0)
    ap.add_argument('--mr-in')
    ap.add_argument('--mr-out')
    ap.add_argument('--metal', type=float)
    ap.add_argument('--rough', type=float)
    ap.add_argument('--prim', type=int, default=0)
    ap.add_argument('--rings', action='store_true')
    a = ap.parse_args()
    G = Glb(a.glb)
    doc = G.doc
    names = [n.get('name', '') for n in doc['nodes']]
    skin = doc['skins'][0]
    jn = [names[j] for j in skin['joints']]
    ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    bindpos = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
    node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
    prim = doc['meshes'][node['mesh']]['primitives'][a.prim]
    P = G.accessor(prim['attributes']['POSITION'])
    J = G.accessor(prim['attributes']['JOINTS_0'])
    W = G.accessor(prim['attributes']['WEIGHTS_0'])
    T = G.accessor(prim['indices']).reshape(-1, 3)
    sides = a.side.split(',')
    axes = {}
    arm_w = {}
    for side in sides:
        sj = {k: sorted([n for n in jn if side_of(n) == side and kind_of(n) == k], key=len)
              for k in ('upper', 'forearm', 'hand')}
        e, w = bindpos[sj['forearm'][0]], bindpos[sj['hand'][0]]
        L = float(np.linalg.norm(w - e))
        axes[side] = (e, (w - e) / L, L)
        chain = [jn.index(n) for n in jn if side_of(n) == side and re.search(r'arm|hand|finger|thumb|wrist', n, re.I)]
        arm_w[side] = (W * np.isin(J, chain)).sum(1)
        print(f'AXIS {side} {sj["forearm"][0]} -> {sj["hand"][0]} length {L:.3f}')
    if a.rings:
        for side in sides:
            e, ax, L = axes[side]
            d = P - e
            t = d @ ax / L
            r = np.linalg.norm(d - np.outer(d @ ax, ax), axis=1) * 100
            sel = (arm_w[side] > 0.5) & (r < 10)
            print('RINGS', side)
            for s in np.arange(-0.10, 1.10, 0.01):
                m = sel & (t >= s) & (t < s + 0.01)
                if m.any():
                    print(f'  t {s:+.2f} n {m.sum():3d} r med {np.median(r[m]):5.2f} max {r[m].max():5.2f}')
        return
    img = np.asarray(Image.open(a.bc_in).convert('RGB'), np.float32) / 255
    size = img.shape[0]
    res = img.copy()
    changed = np.zeros(img.shape[:2], np.uint8)
    # rest positions of the whole primitive (for colour samples) and of each arm's triangles
    need_all = a.colour.startswith('sample:') or (a.trim_colour or '').startswith('sample:')
    pos_all = raster(G, prim, size, np.ones(len(T), bool)) if need_all else None
    colour, n_c = parse_colour(a.colour, img, pos_all)
    trim_c, n_t = parse_colour(a.trim_colour, img, pos_all) if a.trim_colour else (None, 0)
    print('COLOUR', (colour * 255).round(), n_c, 'TRIM', None if trim_c is None else (trim_c * 255).round(), n_t)
    mr = np.asarray(Image.open(a.mr_in).convert('RGB'), np.float32) / 255 if a.mr_in else None
    mr_res = mr.copy() if mr is not None else None
    for side in sides:
        e, ax, L = axes[side]
        tri = (arm_w[side][T] > 0.5).all(1)
        pos = raster(G, prim, size, tri)
        ok = np.isfinite(pos[..., 0])
        d = np.where(ok[..., None], pos - e, 0)
        along = d @ ax
        t = along / L
        r = np.linalg.norm(d - along[..., None] * ax, axis=-1) * 100
        region = ok & (t >= a.t0) & (t <= a.t1) & (r >= a.rmin)
        lum = img @ LUMA
        ref = float(np.median(lum[region])) if region.any() else 0.5
        k = np.clip(lum / max(ref, 1e-3), 0.55, 1.6) ** a.gamma
        target = colour[None, None] * k[..., None]
        if trim_c is not None and a.trim > 0:
            rim = region & ((along - a.t0 * L < a.trim / 100) | (a.t1 * L - along < a.trim / 100))
            target = np.where(rim[..., None], trim_c[None, None] * k[..., None], target)
            changed[rim] = 2
        alpha = ndimage.gaussian_filter(region.astype(np.float32), 0.7)
        alpha = np.where(ok, np.clip(alpha * 1.5, 0, 1), 0)
        alpha[region] = 1
        res = res * (1 - alpha[..., None]) + np.clip(target, 0, 1) * alpha[..., None]
        changed[region & (changed == 0)] = 1
        if mr_res is not None:
            m2 = region
            if mr.shape[0] != size:
                m2 = np.asarray(Image.fromarray(region.astype(np.uint8) * 255).resize(mr.shape[1::-1], Image.NEAREST)) > 0
            if a.rough is not None:
                mr_res[m2, 1] = a.rough
            if a.metal is not None:
                mr_res[m2, 2] = a.metal
        print(f'REGION {side} texels {int(region.sum())} ref luma {ref:.3f}')
    Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(a.bc_out)
    if mr_res is not None:
        Image.fromarray((np.clip(mr_res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(a.mr_out)
    ov = (img * 0.4 * 255).astype(np.uint8)
    ov[changed == 1] = (255, 200, 60)
    ov[changed == 2] = (255, 60, 60)
    Image.fromarray(ov).save(a.overlay)
    print('BRACER', a.bc_out, 'changed', int((changed > 0).sum()))


main()
