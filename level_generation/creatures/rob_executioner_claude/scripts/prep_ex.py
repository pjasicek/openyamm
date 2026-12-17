#!/usr/bin/env python3
"""Executioner Meshy uploads from the gated masters (references_hd 00-04; reviewers r1-r3 and the coordinator,
2026-12-11), after rob_archdevil_claude prep_ad.py:
- alpha < 16 -> 0 (every view carries alpha 1-3 haze, r3), alpha >= 240 -> 255; partial-alpha pixels more than 3 px
  from the solid figure cleared; RGB zeroed under alpha 0;
- one skin tone: the profiles 03/04 get a per-channel gain on their skin (red-dominant, opaque, soft-edged mask) so the
  skin median matches 01_front's;
- the chest pentagram turned point-down (Maestro's is inverted; r2's paint fix): in 00, 01, 03 and 04 the gold
  component in a chest window (the ring with its star) is found, and the pixels inside its ellipse (bounding box plus
  2 px) are flipped top to bottom about the ellipse's centre: the ring maps onto itself, the star turns over.
Writes <out>/<view>.png, <out>/prep_report.json and <out>/pentagram_sheet.png (before / after crops).
Args: <references_hd dir> <out dir>"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
VIEWS = ('00_three_quarter', '01_front', '02_back', '03_left', '04_right')
WIN = {'00_three_quarter': (470, 520, 615, 655), '01_front': (425, 470, 605, 645),
       '03_left': (365, 490, 445, 645), '04_right': (575, 490, 650, 645)}     # x0, y0, x1, y1
rep = {}; crops = []
RING_PX = 9.0     # the ring band kept as painted, measured in from the fitted outer edge


def skin(a):
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    return (al == 255) & (r > 70) & (r > 1.6 * g) & (r > 1.6 * b)


def flip_pentagram(a, win, interior_only=False):
    x0, y0, x1, y1 = win
    sub = a[y0:y1, x0:x1]
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    gold = (r > 140) & (g > 100) & (b < 110) & (r - b > 70) & (sub[..., 3] == 255)
    lab, n = ndimage.label(ndimage.binary_closing(gold, iterations=1))
    if not n:
        return None
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    ys, xs = np.nonzero(lab == k)
    bx0, bx1, by0, by1 = xs.min() + x0 - 2, xs.max() + x0 + 2, ys.min() + y0 - 2, ys.max() + y0 + 2
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2; rx, ry = (bx1 - bx0) / 2, (by1 - by0) / 2
    yy, xx = np.mgrid[by0:by1 + 1, bx0:bx1 + 1]
    if not interior_only:
        # the front view: the ring is an upright circle, so the whole disc flips onto itself
        inside = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
        src_y = np.clip(np.round(2 * cy - yy).astype(int), 0, a.shape[0] - 1)
        patch = a[src_y, xx].copy()
        region = a[by0:by1 + 1, bx0:bx1 + 1]
        region[inside] = patch[inside]
        return dict(box=[int(bx0), int(by0), int(bx1), int(by1)], gold_px=int(len(xs)), mode='disc')
    # tilted (00) or cut by the vest's edge (03, 04): the ring's outer edge is fitted as a general ellipse (pixels of
    # the component on its convex hull's border, leaving out long straight hull edges: the chord where the vest cuts
    # the ring); inside it, pixels come from their reflection in the frame where the ellipse is a circle, across the
    # line perpendicular to the image vertical. The ellipse maps onto itself, so the ring stays and the star turns.
    from scipy.spatial import ConvexHull
    pts = np.c_[xs + x0, ys + y0].astype(float); hv = pts[ConvexHull(pts).vertices]
    edges = np.roll(hv, -1, 0) - hv; elen = np.linalg.norm(edges, axis=1); per = elen.sum()
    def seg_d(p, a_, e_):
        t = np.clip(((p - a_) @ e_) / max(e_ @ e_, 1e-9), 0, 1); return np.linalg.norm(p - (a_ + t[:, None] * e_), axis=1)
    D = np.stack([seg_d(pts, hv[i], edges[i]) for i in range(len(hv))], 1)
    near_e = D.argmin(1); on = (D.min(1) < 2.0) & (elen[near_e] < 0.2 * per)
    P = pts[on]; X, Y = P[:, 0], P[:, 1]
    Dm = np.c_[X * X, X * Y, Y * Y, X, Y, np.ones_like(X)]
    _, _, Vt = np.linalg.svd(Dm, full_matrices=False); A_, B_, C_, D_, E_, F_ = Vt[-1]
    M = np.array([[A_, B_ / 2], [B_ / 2, C_]]); c = np.linalg.solve(2 * M, [-D_, -E_])
    k = -(F_ + 0.5 * np.array([D_, E_]) @ c)
    M = M / k                                            # (p - c)^T M (p - c) = 1
    if np.any(np.linalg.eigvalsh(M) <= 0):
        return dict(mode='ellipse fit failed')
    w_, V_ = np.linalg.eigh(M); T = V_ @ np.diag(np.sqrt(w_)) @ V_.T; Ti = np.linalg.inv(T)
    u = T @ np.array([0.0, 1.0]); u /= np.linalg.norm(u); R = np.eye(2) - 2 * np.outer(u, u)
    S = Ti @ R @ T
    yy, xx = np.mgrid[by0:by1 + 1, bx0:bx1 + 1]
    q = np.c_[xx.ravel() - c[0], yy.ravel() - c[1]]
    rho = np.sqrt(np.maximum(np.einsum('ij,jk,ik->i', q, M, q), 1e-12))
    gap_px = (1.04 - rho) * np.linalg.norm(q, axis=1) / rho            # pixels in from the fitted outer edge (+4 %)
    inside = (rho <= 1.04) & (gap_px > RING_PX)         # the painted ring is no exact ellipse: it keeps its own pixels
    sp = q @ S.T + c
    sx = np.clip(np.round(sp[:, 0]).astype(int), 0, a.shape[1] - 1); sy = np.clip(np.round(sp[:, 1]).astype(int), 0, a.shape[0] - 1)
    patch = a[sy, sx].copy()
    iy, ix = yy.ravel()[inside], xx.ravel()[inside]
    a[iy, ix] = patch[inside]
    radii = 1 / np.sqrt(w_)
    return dict(box=[int(bx0), int(by0), int(bx1), int(by1)], gold_px=int(len(xs)), mode='ellipse',
                centre=np.round(c, 1).tolist(), radii=np.round(radii, 1).tolist(), fit_px=int(on.sum()), flipped_px=int(inside.sum()))


ref = None
for n in VIEWS:
    a = np.asarray(Image.open(src / f'{n}.png').convert('RGBA')).astype(np.float32)
    al = a[..., 3]
    r_ = {'haze_lt16': int(((al > 0) & (al < 16)).sum()), 'partial': int(((al > 0) & (al < 240)).sum())}
    solid = (al >= 240).astype(np.uint8) * 255
    near = np.asarray(Image.fromarray(solid).filter(ImageFilter.MaxFilter(7))) > 0
    al = np.where(al >= 240, 255, al); al = np.where(al < 16, 0, al); al = np.where((al < 255) & ~near, 0, al)
    a[..., 3] = al
    m = skin(a)
    if n == '01_front':
        ref = np.median(a[m][:, :3], 0)
    elif n in ('03_left', '04_right'):
        med = np.median(a[m][:, :3], 0); gain = ref / np.maximum(med, 1)
        w = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
        a[..., :3] = a[..., :3] * (1 - w) + np.clip(a[..., :3] * gain, 0, 255) * w
        r_['skin_gain'] = gain.round(3).tolist()
    if n in WIN:
        x0, y0, x1, y1 = WIN[n]
        before = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').crop((x0 - 10, y0 - 10, x1 + 10, y1 + 10))
        r_['pentagram'] = flip_pentagram(a, WIN[n], interior_only=(n != '01_front'))
        after = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').crop((x0 - 10, y0 - 10, x1 + 10, y1 + 10))
        crops.append((n, before, after))
    a[..., :3][al == 0] = 0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(out / f'{n}.png')
    r_.update(after_partial=int(((al > 0) & (al < 255)).sum()), solid=int((al == 255).sum()))
    rep[n] = r_
H = max(c[1].size[1] for c in crops); W = sum(c[1].size[0] for c in crops) * 2 + 10 * len(crops)
sheet = Image.new('RGBA', (W, H), (40, 40, 40, 255)); x = 0
for n, b, a_ in crops:
    sheet.paste(b, (x, 0), b); x += b.size[0]; sheet.paste(a_, (x, 0), a_); x += a_.size[0] + 10
sheet.save(out / 'pentagram_sheet.png')
json.dump(rep, open(out / 'prep_report.json', 'w'), indent=1)
print(json.dumps(rep))
