"""Forearm fix (rob_fix_fa, 2026-12-12): paint across the rings where tube_ring.py set the forearm tube's rims on the
upper arm and the hand. The tube texels near a ring carried the old flange's and wrist lip's paint (rim shading,
creases, dark notch shadows), now stretched over the ring zone. Each such texel keeps its own fine detail (its luma
over its 1 cm neighbourhood's, clipped) on the colour of the skin just across the ring (median of the nearest visible
upper-arm / hand texels), blended in by smoothstep from the ring (1) to `zone` t into the tube (0). The skin just
across the ring (its contact shadow under the old rim) goes the same way over `near` t; the colour source is the skin
`src0..src1` t across the ring. Last, dark blobs on the tube (their `blob_k`-texel mean below
`blob` x the `blob_ref_k`-texel mean round them) are lifted.
Texel positions come from tube_texmap.py run on the ringed body (rest positions after the reshape).
Usage: rim_paint.py <bc in> <texmap npz> <bc out> --ring-top R,L --ring-wrist R,L [--zone 0.15] [--wrist-zone 0.08]
       [--detail 0.15] [--near 0.08] [--src0 0.08] [--src1 0.2] [--wrist-near 0.03] [--wrist-src0 0.03]
       [--wrist-src1 0.10] [--blob 0.9] [--blob-k 400] [--blob-ref-k 800]
       [--blob-light 0] [--tone 1] [--spot u,v,radius_cm;...] [--spot-detail 0.06]
       [--nm <normal png, edited in place>]"""
import argparse

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
ap.add_argument('bc')
ap.add_argument('texmap')
ap.add_argument('out')
ap.add_argument('--ring-top', required=True)
ap.add_argument('--ring-wrist', required=True)
ap.add_argument('--zone', type=float, default=0.15)
ap.add_argument('--wrist-zone', type=float, default=0.08)
ap.add_argument('--detail', type=float, default=0.15)
ap.add_argument('--near', type=float, default=0.08)
ap.add_argument('--src0', type=float, default=0.08)
ap.add_argument('--src1', type=float, default=0.20)
ap.add_argument('--wrist-near', type=float, default=0.03)
ap.add_argument('--wrist-src0', type=float, default=0.03)
ap.add_argument('--wrist-src1', type=float, default=0.10)
ap.add_argument('--blob', type=float, default=0.9)
ap.add_argument('--blob-k', type=int, default=400)
ap.add_argument('--tone', type=int, default=1)
ap.add_argument('--blob-ref-k', type=int, default=800)
ap.add_argument('--blob-light', type=int, default=0)
ap.add_argument('--spot', default='')
ap.add_argument('--spot-detail', type=float, default=0.06)
ap.add_argument('--nm', default=None)          # tangent normal map: flattened in place with the same weights
a = ap.parse_args()
img = np.asarray(Image.open(a.bc).convert('RGB'), np.float64)
tm = np.load(a.texmap)
pos, part, tt = tm['pos'], tm['part'], tm['t']
out = img.copy()
wmap = np.zeros(img.shape[:2])                 # blend weight per texel (for the normal map)
LW = np.array([0.299, 0.587, 0.114])
for si, side in enumerate(('R', 'L')):
    tube_id, inner_id = (1, 3) if side == 'R' else (2, 4)
    ring_top = float(a.ring_top.split(',')[si])
    ring_wr = float(a.ring_wrist.split(',')[si])
    tube = part == tube_id
    inner = (part == inner_id) | (part == 5)
    ty, tx = np.nonzero(tube)
    tp = pos[ty, tx]
    sk_sel = inner & np.isfinite(tt)
    # (0) tone: the whole tube to the upper arm's median luma (skin src0..src1 t above the top ring)
    if a.tone:
        uy, ux = np.nonzero(sk_sel & (tt > ring_top - a.src1) & (tt < ring_top - a.src0))
        g0 = float(np.clip(np.median(img[uy, ux] @ LW) / np.median(img[ty, tx] @ LW), 0.85, 1.1))
        out[ty, tx] = np.clip(img[ty, tx] * g0, 0, 255)
        print(f'SIDE {side} tone: tube gain {g0:.3f} to the upper arm median luma')
    tcol = out[ty, tx].copy()
    tl = tcol @ LW
    tree_t = cKDTree(tp)
    for name, ring, zone, near, s0, s1, sgn in (
            ('top', ring_top, a.zone, a.near, a.src0, a.src1, 1),
            ('wrist', ring_wr, a.wrist_zone, a.wrist_near, a.wrist_src0, a.wrist_src1, -1)):
        # skin colour away from the ring on the far side (past its contact shadow): the target for both sides
        dd = (ring - tt) * sgn                            # t out of the tube, across this ring
        sy, sx = np.nonzero(sk_sel & (dd > s0) & (dd < s1))
        if len(sy) < 50:
            print(f'SIDE {side} {name}: only {len(sy)} skin texels across the ring, skipped')
            continue
        src_tree = cKDTree(pos[sy, sx])
        scol = img[sy, sx]
        k = min(300, len(sy))
        # (1) tube side: ring (1) -> zone (0); (2) skin side: ring (1) -> near (0)
        ny, nx = np.nonzero(sk_sel & (dd > -0.02) & (dd < near))
        nl = img[ny, nx] @ LW
        for label, yy, xx, dist, width, own_l in (
                ('tube', ty, tx, (tt[ty, tx] - ring) * sgn, zone, tl),
                ('skin', ny, nx, (ring - tt[ny, nx]) * sgn, near, nl)):
            sel = (dist > -0.02) & (dist < width)
            if not sel.any():
                continue
            p_ = pos[yy[sel], xx[sel]]
            _, nb = src_tree.query(p_, k=k)
            target = np.median(scol[nb], axis=1)
            _, nb2 = cKDTree(pos[yy, xx]).query(p_, k=60)
            local = own_l[nb2].mean(1)
            det = np.clip(own_l[sel] / np.maximum(local, 1.0), 1 - a.detail, 1 + a.detail)
            new = np.clip(target * det[:, None], 0, 255)
            x = np.clip(1 - dist[sel] / width, 0, 1)
            wgt = (x * x * (3 - 2 * x))[:, None]
            before = out[yy[sel], xx[sel]].copy()
            out[yy[sel], xx[sel]] = before * (1 - wgt) + new * wgt
            wmap[yy[sel], xx[sel]] = np.maximum(wmap[yy[sel], xx[sel]], wgt[:, 0])
            print(f'SIDE {side} {name} {label}: ring t {ring:+.3f}, {int(sel.sum())} texels toward the skin '
                  f'{s0:.2f}..{s1:.2f} t across (median rgb {np.median(scol, 0).round().astype(int).tolist()}), '
                  f'mean luma {(before @ LW).mean():.1f} -> {(out[yy[sel], xx[sel]] @ LW).mean():.1f}')
    # (3) dark blobs on the tube (old notch and flange shadows, a few cm across): gain up to the tube's median
    if a.blob > 0:
        cur = out[ty, tx]
        cl = cur @ LW
        _, nb3 = tree_t.query(tp, k=a.blob_k)
        mid = cl[nb3].mean(1)
        _, nb4 = tree_t.query(tp, k=a.blob_ref_k)
        ref = cl[nb4].mean(1)
        rel = mid / np.maximum(ref, 1.0)
        # dark patches below `blob`, and (with --blob-light) light ones above 1 / blob, toward the neighbourhood
        x = np.clip((a.blob - rel) / 0.06, 0, 1)
        if a.blob_light:
            x = np.maximum(x, np.clip((rel - 1 / a.blob) / 0.06, 0, 1))
        g = 1 + (np.clip(ref / np.maximum(mid, 1.0), 0.7, 1.6) - 1) * (x * x * (3 - 2 * x))
        out[ty, tx] = np.clip(cur * g[:, None], 0, 255)
        print(f'SIDE {side} blobs: {int((np.abs(g - 1) > 0.03).sum())} tube texels changed > 3 % toward their '
              f'{a.blob_ref_k}-texel neighbourhood (max gain {g.max():.2f})')
# (4) spots (--spot u,v,radius_cm;...): painted relief left from the old flange notches; texels within the radius of
# the spot texel's rest position (same part) take the colour of the ring round them (r..r+1.5 cm) times their own fine
# detail (30-texel luma ratio, clipped), feathered over the outer 30 % of the radius
H, Wd = part.shape
for spec in [x for x in a.spot.split(';') if x]:
    u_, v_, rad = (float(x) for x in spec.split(','))
    sx_, sy_ = int(u_ * Wd), int(v_ * H)
    pid = part[sy_, sx_]
    if pid == 0:
        print('SPOT', spec, 'not on a forearm part, skipped')
        continue
    py, px = np.nonzero(part == pid)
    pp = pos[py, px]
    c0 = pos[sy_, sx_]
    dist = np.linalg.norm(pp - c0, axis=1) * 100
    ins = dist < rad
    ring_ = (dist >= rad) & (dist < rad + 1.5)
    cur = out[py, px]
    cl = cur @ LW
    _, nbr = cKDTree(pp[ring_]).query(pp[ins], k=min(200, int(ring_.sum())))
    target = cur[ring_][nbr].mean(1)
    _, nbf = cKDTree(pp).query(pp[ins], k=30)
    det = np.clip(cl[ins] / np.maximum(cl[nbf].mean(1), 1.0), 1 - a.spot_detail, 1 + a.spot_detail)
    x = np.clip((rad - dist[ins]) / (0.3 * rad), 0, 1)
    wgt = (x * x * (3 - 2 * x))[:, None]
    out[py[ins], px[ins]] = cur[ins] * (1 - wgt) + np.clip(target * det[:, None], 0, 255) * wgt
    print(f'SPOT {spec}: part {pid}, {int(ins.sum())} texels, luma {cl[ins].mean():.1f} -> '
          f'{(out[py[ins], px[ins]] @ LW).mean():.1f} (ring {cl[ring_].mean():.1f})')
Image.fromarray(out.round().astype(np.uint8)).save(a.out)
if a.nm:
    nm = np.asarray(Image.open(a.nm).convert('RGB'), np.float64)
    f = img.shape[0] // nm.shape[0]
    wn = wmap.reshape(nm.shape[0], f, nm.shape[1], f).max(axis=(1, 3))[:, :, None]
    flat = np.array([128.0, 128.0, 255.0])
    Image.fromarray((nm * (1 - wn) + flat * wn).round().astype(np.uint8)).save(a.nm)
    print('RIM NORMALS flattened', int((wn > 0.01).sum()), 'texels of', a.nm)
print('RIM PAINT', a.out)
