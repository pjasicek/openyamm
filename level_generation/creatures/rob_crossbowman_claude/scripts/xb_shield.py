#!/usr/bin/env python3
"""Crossbowman (lane L6b): B's kite shield on his back (Maestro xm1005: a kite shield, blue border, white field, the
blue griffin of the order), a rigid attachment on B_Spine2 authored in that joint's space.

Shape (bind pose, metres): kite outline W wide, from y TOP (round top edge, 3 cm crown) to the point at y BOT;
the upper 30 % of the height straight-sided, then the sides curve in to the point; curved like a cylinder of radius
RC about a vertical axis, convex away from the back; THK thick with a rim strip. Its plane sits behind the back at
z = Z0 (the back's deepest point, y 1.20 m, is z -0.161 with the quiver hidden on B; back_probe.py), leaning with the
back (LEAN deg, top further back).
UVs: the face is a planar projection into u 0..ASPECT, v 0..1 of the 1024 px square map (the outline's box), the back
face and the rim into u 0.70..1.0 (plain colours). Paint: with --face <png> (an orthographic front picture of the
shield whose alpha box is the outline's, e.g. L1's master painted on review/shield/outline_b.png) the face takes it;
without, a stand-in: blue border, white field and the tunic griffin from tier B's front master recoloured blue (the
strap that crossed it there filled in from its edges).
Writes export/rob_crossbowman_shield_b.glb, review/shield/outline_b.png (the face's outline at the map's scale, for
the painter) and review/shield/shield_b_basecolor.png. Usage: xb_shield.py [--face <png>]"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
import xb_mesh as xm  # noqa: E402
from glb_pose import Glb  # noqa: E402

W, TOP, BOT, RC, THK, Z0, LEAN, X0 = 0.40, 1.58, 1.01, 0.70, 0.014, -0.232, -9.0, 0.0
H = TOP - BOT
SIZE = 1024
ASPECT = W / H


def outline(n=48):
    """Counter-clockwise outline (x, y) seen from behind the character (the face side), starting at the point."""
    pts = []
    yk = TOP - 0.30 * H                                     # end of the straight sides
    # right side (his left, +x) from the point up: a curve x = W/2 * (1 - ((yk - y)/(yk - BOT))^1.6)^0.7
    for y in np.linspace(BOT, yk, n // 3, endpoint=False):
        f = (yk - y) / (yk - BOT)
        pts.append((W / 2 * (1 - f ** 1.7) ** 0.62, y))
    for y in np.linspace(yk, TOP - 0.02, n // 8, endpoint=False):
        pts.append((W / 2, y))
    for x in np.linspace(W / 2, -W / 2, n // 3):            # top edge, a shallow arc
        pts.append((x, TOP - 0.02 + 0.03 * (1 - (2 * x / W) ** 2)))
    for y in np.linspace(TOP - 0.02, yk, n // 8, endpoint=False)[1:]:
        pts.append((-W / 2, y))
    for y in np.linspace(yk, BOT, n // 3, endpoint=False):
        f = (yk - y) / (yk - BOT)
        pts.append((-W / 2 * (1 - f ** 1.7) ** 0.62, y))
    return np.array(pts)


def surface(x, y, out=0.0):
    """Bind-pose point of the shield's mid surface at outline coordinates (x, y), pushed `out` along its normal
    (backwards, away from the body)."""
    z = Z0 + (x ** 2) / (2 * RC) - (y - (TOP + BOT) / 2) * np.tan(np.radians(LEAN))
    nx, nz = -x / RC, -1.0
    nn = np.hypot(nx, nz)
    return np.stack([X0 + x + out * nx / nn, y + 0 * x, z + out * nz / nn], -1)


ol = outline()
c = np.array([0.0, BOT + 0.42 * H])
rings = [c + (ol - c) * k for k in np.linspace(0, 1, 5)[1:]]
pts2 = np.vstack([c[None]] + rings)
n = len(ol)
tri = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)]   # wound as the rings below
for r in range(len(rings) - 1):
    a0, b0 = 1 + r * n, 1 + (r + 1) * n
    for j in range(n):
        a, b, cc, d = a0 + j, a0 + (j + 1) % n, b0 + j, b0 + (j + 1) % n
        tri += [[a, cc, b], [b, cc, d]]
tri = np.array(tri)
# the face (outward, -z): seen from behind the character x grows to image LEFT (his left is +x); the projection keeps
# image x = (W/2 - x) / W so the picture reads as seen from behind
uv_face = np.c_[(W / 2 - pts2[:, 0]) / W * ASPECT, (TOP + 0.01 - pts2[:, 1]) / (H + 0.01)]
face = xm.Part('face', surface(pts2[:, 0], pts2[:, 1], THK / 2), tri[:, ::-1], uv_face, 'face')
back_uv = np.c_[0.72 + 0.26 * uv_face[:, 0] / ASPECT, uv_face[:, 1] * 0.6]
back = xm.Part('back', surface(pts2[:, 0], pts2[:, 1], -THK / 2), tri, back_uv, 'back')
# rim strip
o_out = surface(ol[:, 0], ol[:, 1], THK / 2)
o_in = surface(ol[:, 0], ol[:, 1], -THK / 2)
rp = np.vstack([np.vstack([o_out, o_out[:1]]), np.vstack([o_in, o_in[:1]])])
m = n + 1
rt = []
for j in range(n):
    rt += [[j, j + 1, m + j], [j + 1, m + j + 1, m + j]]
per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([ol, ol[:1]]), axis=0), axis=1))]
per = per / per[-1]
rim_uv = np.c_[np.r_[np.full(m, 0.72), np.full(m, 0.98)], np.r_[0.65 + 0.33 * per, 0.65 + 0.33 * per]]
rim = xm.Part('rim', rp, np.array(rt), rim_uv, 'rim')
parts = [face, back, rim]

# ---- paint
img = np.zeros((SIZE, SIZE, 3), np.float32)
BLUE = np.array([38, 52, 150], np.float32)
WHITE = np.array([232, 232, 236], np.float32)
WOOD = np.array([96, 66, 40], np.float32)
img[:] = WOOD
fw = int(ASPECT * SIZE)
poly = [((W / 2 - x) / W * fw, (TOP + 0.01 - y) / (H + 0.01) * SIZE) for x, y in ol]
mask = Image.new('L', (fw, SIZE), 0)
ImageDraw.Draw(mask).polygon(poly, fill=255)
mask_a = np.asarray(mask, np.float32) / 255
outdir = HERE / 'review' / 'shield'
outdir.mkdir(parents=True, exist_ok=True)
Image.fromarray(np.dstack([np.full((SIZE, fw, 3), 255, np.uint8), (mask_a * 255).astype(np.uint8)]), 'RGBA').save(
    outdir / 'outline_b.png')
face_arg = sys.argv[sys.argv.index('--face') + 1] if '--face' in sys.argv else None
if face_arg:
    f = Image.open(face_arg).convert('RGBA')
    bb = f.getchannel('A').point(lambda a: 255 if a > 16 else 0).getbbox()
    f = f.crop(bb).resize((fw, SIZE), Image.Resampling.LANCZOS)
    face_rgb = np.asarray(f.convert('RGB'), np.float32)
else:
    # the border: the mask eroded inside a padded canvas (the outline touches the image's edges, where an unpadded
    # MinFilter repeats the edge and leaves the border off)
    pad = Image.new('L', (fw + 80, SIZE + 80), 0)
    pad.paste(mask, (40, 40))
    inner = np.asarray(pad.filter(ImageFilter.MinFilter(41)), np.float32)[40:-40, 40:-40] / 255
    face_rgb = np.where(inner[..., None] > 0.5, WHITE, BLUE) * np.ones((SIZE, fw, 1), np.float32)
    # the griffin of tier B's front master (white on the blue tunic), recoloured blue, centred on the field
    mst = np.asarray(Image.open(HERE / 'references_hd' / 'tier_b' / '01_front.png').convert('RGB').crop(
        (400, 415, 632, 640)), np.float32)
    lum = mst.mean(2)
    sat = mst.max(2) - mst.min(2)
    g = (lum > 150) & (sat < 60)
    # the master's shoulder strap crosses the griffin's neck and body: under the strap (dilated 4 px) the griffin's
    # signed distance (from the pixels in sight, clipped at 12 px) is filled harmonically from the strap's edges and
    # cut at zero, so the outline runs on across the band (closings and straight bridges drew blocks, 2026-12-11)
    strap = ndimage.binary_dilation((sat > 35) & (lum < 150) & (mst[..., 0] > mst[..., 2]), iterations=4)
    gk, bk = g & ~strap, ~g & ~strap
    sdf = np.clip(np.where(gk, ndimage.distance_transform_edt(~bk), -ndimage.distance_transform_edt(~gk)), -12, 12)
    s = np.where(strap, 0.0, sdf)
    for _ in range(3000):
        p = np.pad(s, 1, mode='edge')
        s = np.where(strap, 0.25 * (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]), sdf)
    g = np.where(strap, s > 0, g)
    band = ndimage.binary_dilation(strap, iterations=4)
    g = np.where(band, ndimage.binary_closing(g, iterations=2), g).astype(np.float32)
    lab, nlab = ndimage.label(g > 0.5)
    sizes = ndimage.sum(np.ones_like(g), lab, range(1, nlab + 1))
    g = np.isin(lab, 1 + np.flatnonzero(sizes >= 120)).astype(np.float32)   # specks the strap edge left
    gi = Image.fromarray((g * 255).astype(np.uint8)).resize((int(fw * 0.74), int(fw * 0.74 * g.shape[0] / g.shape[1])),
                                                            Image.Resampling.LANCZOS)
    ga = np.asarray(gi.filter(ImageFilter.GaussianBlur(0.8)), np.float32)[..., None] / 255
    y0, x0 = int(SIZE * 0.20), (fw - gi.width) // 2
    sub = face_rgb[y0:y0 + gi.height, x0:x0 + gi.width]
    face_rgb[y0:y0 + gi.height, x0:x0 + gi.width] = sub * (1 - ga) + BLUE * ga
noise = np.random.default_rng(3).normal(0, 4, (SIZE, fw, 1)).astype(np.float32)
img[:, :fw] = np.where(mask_a[..., None] > 0, face_rgb + noise, WOOD)
img[int(0.64 * SIZE):, int(0.71 * SIZE):] = BLUE
base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')
base.save(outdir / 'shield_b_basecolor.png')

# ---- into B_Spine2's joint space
g = Glb(HERE / 'export' / 'rob_crossbowman.glb')
names = [nd.get('name') for nd in g.json['nodes']]
skin = g.json['skins'][0]
k = [names[j] for j in skin['joints']].index('B_Spine2')
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)[k].astype(np.float64)
for p in parts:
    p.pos = (np.c_[p.pos, np.ones(len(p.pos))] @ ibm.T)[:, :3]
mr = Image.fromarray(np.dstack([np.zeros((SIZE, SIZE)), np.full((SIZE, SIZE), 0.55 * 255),
                                np.zeros((SIZE, SIZE))]).astype(np.uint8), 'RGB')
ntri = xm.write_glb(HERE / 'export' / 'rob_crossbowman_shield_b.glb', 'Shield', parts, {'base': base, 'mr': mr},
                    'Shield_B')
print('SHIELD', ntri, 'triangles; face', fw, 'x', SIZE, 'px;', 'paint', face_arg or 'stand-in')
