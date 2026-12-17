#!/usr/bin/env python3
"""The Executioner's beard on the body paint (coordinator 2026-12-11: Maestro xm1024 has a fuller goatee running into
a beard along the jaw; ours was a small chin tuft; a paint change). The head set ends just below the lower lip, so
the chin, the jaw's underside and the goatee's point are body faces: their texels are painted the head masters' black
beard here, and compose_head_ex.py's neck-seam feather carries it 3 cm up into the head set.
Region, in the rest pose (metres, the frame of work/uv_ex_uv.npz `co`; the head set's lower rim runs at z 0.534 at
the chin to 0.61 under the ears):
  - a band along the head rim in front of the ears (rim vertices with y < 0.0), 3.6 cm deep at the chin narrowing to
    1.8 cm at |x| 9 cm, with a 1.2 cm soft edge;
  - the goatee's point below the chin: |x| < 2.8 cm narrowing to 0 at z 0.465, front only (y < -0.05).
Colour: Maestro's beard black (sRGB 24, 20, 20) times the paint's own fine detail (luminance over its 3-texel blur,
clipped 0.75-1.3), so the pores read as hair grain. beard_weights(...) -> per-texel weight (0..1) on the atlas;
paint(...) applies it. Used by compose_ex.py --stage final (the weight is also taken out of every tier region, so the
beard stays black in all three tiers)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

BEARD_SRGB = np.array([24, 20, 20]) / 255.0


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def beard_weights(UV, tri, co, head, size):
    """Per-texel beard weight on the body atlas (size x size)."""
    hv = np.unique(tri[head]); bv = np.unique(tri[~head])
    rim = np.intersect1d(hv, bv)
    rim = rim[co[rim, 1] < 0.0]
    cen = co[tri].mean(1)
    near = (~head) & (np.min(np.linalg.norm(cen[:, None, :] - co[rim][None], axis=2), axis=1) < 0.07)
    faces = np.nonzero(near)[0]
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in UV[f]], fill=int(f) + 1)
    fid = np.asarray(im).astype(np.int64)
    iy, ix = np.nonzero(fid > 0); f = fid[iy, ix] - 1
    p = np.stack([(ix + 0.5) / size, 1 - (iy + 0.5) / size], 1)
    a, b, c = UV[f, 0], UV[f, 1], UV[f, 2]
    v0, v1, v2 = b - a, c - a, p - a
    d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1); d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
    den = np.where(np.abs(d00 * d11 - d01 * d01) < 1e-14, 1e-14, d00 * d11 - d01 * d01)
    w1 = np.clip((d11 * d20 - d01 * d21) / den, 0, 1); w2 = np.clip((d00 * d21 - d01 * d20) / den, 0, 1)
    w0 = np.clip(1 - w1 - w2, 0, 1); ws = w0 + w1 + w2
    P = (co[tri[f, 0]] * (w0 / ws)[:, None] + co[tri[f, 1]] * (w1 / ws)[:, None] + co[tri[f, 2]] * (w2 / ws)[:, None])
    # the rim densified (5 mm steps between neighbouring rim vertices) for a smooth band
    R = co[rim]
    pts = [R]
    tr = cKDTree(R)
    for i, q in enumerate(R):
        for j in tr.query_ball_point(q, 0.03):
            if j > i:
                n = int(np.linalg.norm(R[j] - q) / 0.005)
                if n > 1:
                    t = np.linspace(0, 1, n + 1)[1:-1, None]
                    pts.append(q + t * (R[j] - q))
    dist, nn = cKDTree(np.concatenate(pts)).query(P)
    depth = 0.036 - (0.036 - 0.018) * np.clip(np.abs(P[:, 0]) / 0.09, 0, 1)
    band = smooth01((depth - dist) / 0.012 + 0.5) * (P[:, 2] < 0.62)
    half = 0.028 * np.clip((P[:, 2] - 0.465) / (0.535 - 0.465), 0, 1)
    point = smooth01((half - np.abs(P[:, 0])) / 0.008 + 0.5) * (P[:, 1] < -0.05) * (P[:, 2] > 0.465) * (P[:, 2] < 0.56)
    w = np.zeros((size, size))
    w[iy, ix] = np.maximum(band, point)
    return w


def paint(rgb, w):
    """rgb: sRGB 0..1 atlas; w: beard weight. Returns the painted atlas."""
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    detail = np.clip(lum / np.maximum(ndimage.gaussian_filter(lum, 3), 1e-4), 0.75, 1.3)
    beard = BEARD_SRGB[None, None, :] * detail[..., None]
    return rgb * (1 - w[..., None]) + beard * w[..., None]
