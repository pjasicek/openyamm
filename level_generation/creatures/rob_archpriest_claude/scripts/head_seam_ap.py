#!/usr/bin/env python3
"""Colour step across the head-set seam (after claude_shared/head_seam_gain.py, numpy on work/head_tris.npz): for
every edge between a head triangle and a skin (part 1) body triangle, the head colour 2 mm inside the head triangle
(HeadUV, textures/ap_head_basecolor.png) against the body colour 2 mm inside the body triangle (UVMap,
textures/ap_basecolor.png); median linear luminance per side and the gain body / head. Hair-shell faces are left out
(their seam runs into hair). Args: none"""
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
D = np.load(HERE / 'work' / 'head_tris.npz')
P, HU, BU, PT, HD = D['p'], D['hu'], D['bu'], D['part'], D['head'].astype(bool)
head = np.asarray(Image.open(HERE / 'textures' / 'ap_head_basecolor.png').convert('RGB')).astype(np.float32) / 255
body = np.asarray(Image.open(HERE / 'textures' / 'ap_basecolor.png').convert('RGB')).astype(np.float32) / 255
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
key = lambda p: tuple(np.round(p, 5))
edges = {}
for t in np.nonzero(PT == 1)[0]:
    for i in range(3):
        a, b = key(P[t, i]), key(P[t, (i + 1) % 3])
        edges.setdefault(tuple(sorted((a, b))), []).append((t, i))


def inside(t, i, uv, tex):
    """texture colour at the point 2 mm from the edge midpoint toward the opposite corner"""
    m = (P[t, i] + P[t, (i + 1) % 3]) / 2; o = P[t, (i + 2) % 3]
    f = min(0.002 / max(np.linalg.norm(o - m), 1e-6), 0.5)
    w = np.array([0.5 * (1 - f), 0.5 * (1 - f), f]); idx = [i, (i + 1) % 3, (i + 2) % 3]
    u = (uv[t][idx] * w[:, None]).sum(0); h, wd = tex.shape[:2]
    return tex[int(np.clip((1 - u[1]) * h, 0, h - 1)), int(np.clip(u[0] * wd, 0, wd - 1))]


H, B = [], []
for e, fs in edges.items():
    hs = [f for f in fs if HD[f[0]]]; bs = [f for f in fs if not HD[f[0]]]
    if hs and bs:
        H.append(inside(*hs[0], HU, head)); B.append(inside(*bs[0], BU, body))
H, B = lin(np.array(H)), lin(np.array(B)); Y = np.array([0.2126, 0.7152, 0.0722])
lh, lb = np.median(H @ Y), np.median(B @ Y)
print(f'SEAM edges {len(H)} head lum {lh:.4f} body lum {lb:.4f} gain {lb / lh:.3f} head rgb {np.median(H, 0).round(4)} body rgb {np.median(B, 0).round(4)}')
