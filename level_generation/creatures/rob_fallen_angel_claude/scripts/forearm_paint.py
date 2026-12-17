"""Forearm fix paint (rob_fix_fa, 2026-12-12), on the Fallen Angel's fixed base colour (after paint_fix.py), so the
deflated forearm reads as one skin with the upper arm and the hand:

1. tone: the tube texels' mean colour per arm is matched to the upper arm's (t -0.5..-0.2), per channel, as a gain
   that fades in from both of the tube's ends' neighbours (no new edge);
2. creases and contact shadows painted along the old flange, top rim and wrist lip: on every forearm texel (tube and
   the arm parts beside it, t -0.15..1.25), the luma is compared with the median of its 3D neighbours (texels within
   `--radius` cm, by rest position); texels darker by more than `--dark` (0-255 luma) are lifted to the median luma
   (chroma kept as a ratio), fading over the next 6 luma; then a low-frequency lift: the 2.5 cm neighbourhood mean
   luma below the upper arm's skin luma is raised toward it (gain at most 1.35), so the junctions' baked shadow goes.
   Fine detail (pores, veins) stays: only texels darker than their neighbourhood by a clear margin, and the low band.
Texels outside the forearm parts are untouched. Writes the map and an overlay of the changes (red: crease lifts,
yellow: low-frequency lift, blue: tone).
Usage: forearm_paint.py <basecolor png> <texmap npz> <out png> <overlay png> [--radius 1.0] [--dark 10]"""
import argparse

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
ap.add_argument('bc')
ap.add_argument('texmap')
ap.add_argument('out')
ap.add_argument('overlay')
ap.add_argument('--radius', type=float, default=1.0)
ap.add_argument('--dark', type=float, default=10.0)
ap.add_argument('--low-radius', type=float, default=2.5)
a = ap.parse_args()
img = np.asarray(Image.open(a.bc).convert('RGB'), np.float32)
m = np.load(a.texmap)
pos, part, tmap = m['pos'], m['part'], m['t']
LW = np.array([0.299, 0.587, 0.114], np.float32)
res = img.copy()
ov = (img * 0.35).astype(np.uint8)
for si, side in enumerate(('R', 'L')):
    tube = part == 1 + si
    arm = np.isin(part, [1 + si, 3 + si]) & np.isfinite(tmap)
    ref = arm & (part == 3 + si) & (tmap > -0.5) & (tmap < -0.2)
    ref_rgb = img[ref].mean(0)
    ref_luma = float(ref_rgb @ LW)
    # 1. tone gain on the tube
    gain = ref_rgb / np.maximum(img[tube].mean(0), 1)
    gain = np.clip(gain, 0.9, 1.12)
    ys, xs = np.nonzero(tube)
    res[ys, xs] = res[ys, xs] * gain[None]
    ov[ys, xs] = (60, 120, 255)
    print(f'SIDE {side}: upper arm rgb {np.round(ref_rgb).astype(int)}, tube gain {np.round(gain, 3)}')
    # 2. creases: luma against the 3D neighbourhood median
    work = arm & (tmap > -0.15) & (tmap < 1.25)
    ys, xs = np.nonzero(work)
    P = pos[ys, xs].astype(np.float64)
    col = res[ys, xs]
    lum = col @ LW
    tree = cKDTree(P)
    nb = tree.query_ball_point(P, a.radius / 100, workers=4)
    med = np.array([np.median(lum[n]) for n in nb])
    deficit = med - lum
    k = np.clip((deficit - a.dark) / 6.0, 0, 1)
    lift = np.where(k > 0, (lum + k * deficit) / np.maximum(lum, 1), 1.0)
    col = col * lift[:, None]
    lum = col @ LW
    crease = k > 0
    # 3. low band: 2.5 cm mean luma under the skin luma -> raised toward it
    nb2 = tree.query_ball_point(P, a.low_radius / 100, workers=4)
    mean2 = np.array([lum[n].mean() for n in nb2])
    # only where the neighbourhood is clearly darker than skin (baked junction shadow), up to 0.97 of the skin luma
    g2 = np.where(mean2 < 0.92 * ref_luma, np.clip(0.97 * ref_luma / np.maximum(mean2, 1), 1.0, 1.35), 1.0)
    col = col * g2[:, None]
    res[ys, xs] = col
    ov[ys[g2 > 1.03], xs[g2 > 1.03]] = (255, 220, 60)
    ov[ys[crease], xs[crease]] = (255, 60, 60)
    print(f'  forearm texels {len(ys)}, crease lifts {int(crease.sum())}, low-band lifts > 3 % {int((g2 > 1.03).sum())}'
          f' (max gain {g2.max():.2f})')
Image.fromarray(np.clip(res + 0.5, 0, 255).astype(np.uint8)).save(a.out)
Image.fromarray(ov).save(a.overlay)
print('FOREARM PAINT', a.out)
