#!/usr/bin/env python3
"""Paint across a closed graft (audit lane F3, 2026-12-12): after a wrist or forearm bridge, the texels that were
hidden under the old overlap (the hand piece's base inside the forearm's flaps, and the bridge band that reuses
them) carry dark ambient-occlusion paint and a different tone from the skin just across the join. Per side, from a
body dump (f3_dump_mesh.py npz: rest positions, loops, UVMap, face `hand`):

- every face near the forearm axis is rasterised in UV space at the texture's size, so each texel gets its rest
  position and t along the joint segment (elbow 0 -> wrist 1) and its face's `hand` flag;
- the reference tones: the median colour of the body's own texels (hand 0) over `--ref-a` t, and of the hand
  piece's (hand 1) over `--ref-b` t;
- every texel in the zone `--zone` t0,t1 takes the tone eased from ref-a (t0) to ref-b (t1), times its own detail
  (its luma over its `--blur`-px neighbourhood's, clipped to 1 +- `--detail`), blended in by smoothstep over `--fade`
  t at both ends of the zone.
Usage: seam_tone.py <npz> <basecolor in> <basecolor out> --joints 'Bip01 L Forearm,Bip01 L Hand' [--joints ...]
       --zone 0.82,1.04 --ref-a 0.62,0.80 --ref-b 1.06,1.16 [--fade 0.03] [--detail 0.12] [--blur 6] [--radius 0.10]
       [--overlay png] [--ref-a-piece body|hand] [--ref-b-piece hand|body] [--zone-piece all|body|hand]
With `--ref-b-piece body --zone-piece body` it evens out a stretch of one body part (the Horned Demon's gold bracers:
dark smudges baked where the hand stub used to poke through) without touching the hand piece."""
import argparse

import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('npz'); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--joints', action='append', required=True)
ap.add_argument('--zone', required=True)
ap.add_argument('--ref-a', required=True)
ap.add_argument('--ref-b', required=True)
ap.add_argument('--fade', type=float, default=0.03)
ap.add_argument('--detail', type=float, default=0.12)
ap.add_argument('--blur', type=float, default=6)
ap.add_argument('--radius', type=float, default=0.10)
ap.add_argument('--overlay')
ap.add_argument('--ref-a-piece', choices=('hand', 'body'), default='body')
ap.add_argument('--ref-b-piece', choices=('hand', 'body'), default='hand')
ap.add_argument('--zone-piece', choices=('all', 'body', 'hand'), default='all')
a = ap.parse_args()
D = np.load(a.npz)
P = D['P']; loops = D['loops']; start = D['start']; total = D['total']; uv = D['uv_UVMap']
hand = D['f_hand'] if 'f_hand' in D else np.zeros(len(start), int)
head = D['f_head'] if 'f_head' in D else np.zeros(len(start), int)
bones = list(D['bones']); H = D['H']
img = np.asarray(Image.open(a.src).convert('RGB')).astype(np.float32)
alpha = Image.open(a.src).mode == 'RGBA'
S = img.shape[0]
out = img.copy()
lum = img @ np.array([0.299, 0.587, 0.114])
blur = np.asarray(Image.fromarray(lum.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(a.blur))).astype(np.float32)
z0, z1 = (float(x) for x in a.zone.split(','))
ra = [float(x) for x in a.ref_a.split(',')]; rb = [float(x) for x in a.ref_b.split(',')]
ov = np.zeros((S, S, 3), np.uint8)
for js in a.joints:
    ja, jb = js.split(',')
    A = H[bones.index(ja)]; B = H[bones.index(jb)]
    d = B - A; L = np.linalg.norm(d); ax = d / L
    T = np.full((S, S), np.nan); HF = np.full((S, S), -1, np.int8)
    for f in range(len(start)):
        if head[f]:
            continue
        s, n = start[f], total[f]
        vs = loops[s:s + n]
        c = P[vs].mean(0); tc = (c - A) @ ax / L
        if np.linalg.norm((c - A) - ((c - A) @ ax) * ax) > a.radius or not (z0 - 0.4 < tc < z1 + 0.4):
            continue
        for k in range(1, n - 1):
            ids = [0, k, k + 1]
            U = uv[[s + i for i in ids]] * [S, S]; U[:, 1] = S - U[:, 1]
            X = P[[vs[i] for i in ids]]
            x0, x1 = int(max(0, np.floor(U[:, 0].min()))), int(min(S - 1, np.ceil(U[:, 0].max())))
            y0, y1 = int(max(0, np.floor(U[:, 1].min()))), int(min(S - 1, np.ceil(U[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax_, ay), (bx, by), (cx, cy) = U
            den = (by - cy) * (ax_ - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
            w1 = ((cy - ay) * (gx - cx) + (ax_ - cx) * (gy - cy)) / den
            w2 = 1 - w0 - w1
            m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
            if not m.any():
                continue
            pos = w0[..., None] * X[0] + w1[..., None] * X[1] + w2[..., None] * X[2]
            tt = (pos - A) @ ax / L
            sub = T[y0:y1 + 1, x0:x1 + 1]; sh = HF[y0:y1 + 1, x0:x1 + 1]
            sub[m] = tt[m]; sh[m] = hand[f]
    refA = np.median(img[(HF == (1 if a.ref_a_piece == 'hand' else 0)) & (T >= ra[0]) & (T <= ra[1])], axis=0)
    refB = np.median(img[(HF == (1 if a.ref_b_piece == 'hand' else 0)) & (T >= rb[0]) & (T <= rb[1])], axis=0)
    zone = ~np.isnan(T) & (T >= z0 - a.fade) & (T <= z1 + a.fade)
    if a.zone_piece != 'all':
        zone &= HF == (1 if a.zone_piece == 'hand' else 0)
    t = T[zone]
    k = np.clip((t - z0) / max(z1 - z0, 1e-6), 0, 1); k = k * k * (3 - 2 * k)
    tone = (1 - k)[:, None] * refA + k[:, None] * refB
    det = np.clip(lum[zone] / np.maximum(blur[zone], 1), 1 - a.detail, 1 + a.detail)
    e = np.minimum(np.clip((t - (z0 - a.fade)) / a.fade, 0, 1), np.clip(((z1 + a.fade) - t) / a.fade, 0, 1))
    e = e * e * (3 - 2 * e)
    new = tone * det[:, None]
    out[zone] = (1 - e)[:, None] * img[zone] + e[:, None] * new
    ov[zone] = (np.array([255, 0, 0]) * e[:, None]).astype(np.uint8)
    print('SEAMTONE', js, 'texels', int(zone.sum()), 'refA', np.round(refA).tolist(), 'refB', np.round(refB).tolist(),
          'zone mean before', np.round(img[zone].mean(0)).tolist(), 'after', np.round(out[zone].mean(0)).tolist())
res = Image.fromarray(out.clip(0, 255).astype(np.uint8))
if alpha:
    res.putalpha(Image.open(a.src).getchannel('A'))
res.save(a.out)
if a.overlay:
    Image.fromarray(np.maximum(ov, (img * 0.5).astype(np.uint8))).save(a.overlay)
print('WROTE', a.out)
