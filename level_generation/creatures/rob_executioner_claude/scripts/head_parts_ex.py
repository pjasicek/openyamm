#!/usr/bin/env python3
"""Part-ID renders of the Executioner head mesh with the five cameras of head_renders_ex.py (three reviewers,
2026-12-11: the masters' outer outline was exact but the inner boundaries had moved 10-45 px: horns over the hair,
ear backs over the hair cap in the back view). Per pixel (supersampled 2x, nearest face, no antialiasing): the face
under it, its part, and the head paint's colour class there.
Parts, per face: horn (connected pieces other than the skin piece, or the head paint ivory/brown-tipped there),
hair (dark paint), ear (skin faces of the pointed-ear flaps, ears_lib.EAR_BOX on both sides), face (other skin), mouth
(skin-piece faces painted neither skin, hair nor horn: teeth, lips' inside, eye glow are left to the paint class).
The per-pixel class is the paint's own class at that pixel (so a face that straddles hair and skin splits as the
paint does); ear and horn come from the face's part. Writes <out>/<view>_parts.png (index colours, alpha 0 outside),
<out>/<view>_parts.npy (uint8 ids: 0 outside, 1 hair, 2 face skin, 3 horn near the skull, 4 ear, 5 fire/eyes,
6 mouth/other, 7 outer horn with its dark tips: faces more than 17 cm off the centre line),
<out>/sheet.png. Args: <head upload glb> <head basecolor png> <out dir> [size]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parent))
from head_raster import axes
from glb_mesh import read_mesh
import ears_lib

src, texp, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 1024
P, _, UV, T = read_mesh(src)
B = np.c_[P[:, 0], -P[:, 2], P[:, 1]]
TX = np.asarray(Image.open(texp).convert('RGB'), float) / 255
VIEWS = [('01_front', 'front'), ('00_three_quarter', 'yaw:-45'), ('03_left', 'right'), ('02_back', 'back'),
         ('04_right', 'left')]
PAL = {0: (0, 0, 0), 1: (25, 25, 25), 2: (200, 40, 40), 3: (235, 215, 160), 4: (255, 90, 200), 5: (255, 150, 0),
       6: (80, 120, 255), 7: (190, 160, 110)}


def paint_class(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-6)
    c = np.full(r.shape, 6, np.uint8)
    hair = (mx < 0.27) & (sat < 0.55)
    skin = (r > 0.22) & (r > 1.6 * g) & (r > 1.6 * b)
    horn = (mx > 0.3) & (sat < 0.5) & (r >= g) & (g >= 0.9 * b) & ~skin
    fire = (r > 0.75) & (g > 0.35) & (b < 0.45) & (sat > 0.45)
    c[hair] = 1; c[skin] = 2; c[horn] = 3; c[fire] = 5
    return c


# parts per face: the skin piece (ears_lib) vs other pieces (horns, mouth bits); ear flaps by the ear box
_, weld = np.unique(np.round(B * 1e5).astype(np.int64), axis=0, return_inverse=True)   # glTF splits UV seams
TW = weld.reshape(-1)[T]
skin_v = set(ears_lib.skin_piece(TW).tolist())
skin_set = np.array([all(int(v) in skin_v for v in t) for t in TW])
cm = B[T].mean(1) * 100                                   # face centres, cm (ears_lib works in cm)
bx = ears_lib.EAR_BOX
ear_face = skin_set & (np.abs(cm[:, 0]) >= bx['x_min']) & (cm[:, 1] >= bx['y_min']) & (cm[:, 1] <= bx['y_max']) & \
    (cm[:, 2] >= bx['z_min']) & (cm[:, 2] <= bx['z_max'] + 6)
ext = {}
for name, v in VIEWS:
    ax, ay, _ = axes(v); S = np.c_[B @ ax, B @ ay]
    ext[name] = (S.min(0), S.max(0))
span = max(max(hi - lo) for lo, hi in ext.values()) / 0.8
SS = 2 * SIZE
tiles = []
for name, v in VIEWS:
    ax, ay, az = axes(v)
    lo, hi = ext[name]; c = (lo + hi) / 2
    box_lo = np.array([c[0] - span / 2, c[1] - span / 2])
    px = SS + 20; sc = (px - 20) / span
    W = H = int(span * sc) + 20
    S3 = np.c_[B @ ax, B @ ay, B @ az]
    Z = np.full((H, W), -1e9); FID = np.full((H, W), -1, np.int64); CLS = np.zeros((H, W), np.uint8)
    for fi, t in enumerate(T):
        a, b_, c3 = S3[t]
        n = np.cross(b_ - a, c3 - a)
        if np.linalg.norm(n) < 1e-12 or n[2] < 0:
            continue
        q = np.array([[(p[0] - box_lo[0]) * sc + 10, H - 10 - (p[1] - box_lo[1]) * sc, p[2]] for p in (a, b_, c3)])
        x0, x1 = int(max(0, np.floor(q[:, 0].min()))), int(min(W - 1, np.ceil(q[:, 0].max())))
        y0, y1 = int(max(0, np.floor(q[:, 1].min()))), int(min(H - 1, np.ceil(q[:, 1].max())))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-12: continue
        w0 = ((q[1, 1] - q[2, 1]) * (xs - q[2, 0]) + (q[2, 0] - q[1, 0]) * (ys - q[2, 1])) / d
        w1 = ((q[2, 1] - q[0, 1]) * (xs - q[2, 0]) + (q[0, 0] - q[2, 0]) * (ys - q[2, 1])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not m.any(): continue
        z = w0 * q[0, 2] + w1 * q[1, 2] + w2 * q[2, 2]
        sub = Z[y0:y1 + 1, x0:x1 + 1]; upd = m & (z > sub)
        if not upd.any(): continue
        sub[upd] = z[upd]; FID[y0:y1 + 1, x0:x1 + 1][upd] = fi
        uv = UV[t]
        u = w0[upd] * uv[0, 0] + w1[upd] * uv[1, 0] + w2[upd] * uv[2, 0]
        vv = w0[upd] * uv[0, 1] + w1[upd] * uv[1, 1] + w2[upd] * uv[2, 1]
        ti = np.clip((vv * TX.shape[0]).astype(int), 0, TX.shape[0] - 1)
        tj = np.clip((u * TX.shape[1]).astype(int), 0, TX.shape[1] - 1)
        pc = paint_class(TX[ti, tj])
        if ear_face[fi]:
            pc = np.where(pc == 2, 4, pc)          # ear skin
        elif not skin_set[fi]:
            pc = np.where((pc == 1) | (pc == 2), pc, np.where(pc == 5, 5, 3))   # other pieces: horn unless painted so
        if abs(cm[fi, 0]) > 17:
            pc = np.full(pc.shape, 7, np.uint8)     # beyond the ears only horn: its outer part with the dark tips
        CLS[y0:y1 + 1, x0:x1 + 1][upd] = pc
    CLS = CLS[10:10 + SS, 10:10 + SS]; FID = FID[10:10 + SS, 10:10 + SS]
    # down to SIZE by majority of each 2x2 block (no blends between classes)
    blk = CLS.reshape(SIZE, 2, SIZE, 2).transpose(0, 2, 1, 3).reshape(SIZE, SIZE, 4)
    inside = (FID.reshape(SIZE, 2, SIZE, 2).transpose(0, 2, 1, 3).reshape(SIZE, SIZE, 4) >= 0).sum(-1) >= 2
    counts = np.stack([(blk == k).sum(-1) for k in range(8)], -1); counts[..., 0] = 0
    ids = np.where(inside, counts.argmax(-1), 0).astype(np.uint8)
    np.save(out / f'{name}_parts.npy', ids)
    rgba = np.zeros((SIZE, SIZE, 4), np.uint8)
    for k, col in PAL.items():
        rgba[ids == k, :3] = col
    rgba[..., 3] = (ids > 0) * 255
    Image.fromarray(rgba).save(out / f'{name}_parts.png'); tiles.append(rgba)
    print(name, {k: int((ids == k).sum()) for k in range(1, 8)})
sheet = Image.new('RGBA', (SIZE * 5, SIZE), (128, 128, 128, 255))
for i, t in enumerate(tiles):
    sheet.alpha_composite(Image.fromarray(t), (SIZE * i, 0))
sheet.convert('RGB').resize((SIZE * 5 // 2, SIZE // 2), Image.NEAREST).save(out / 'sheet.png')
print('ear faces', int(ear_face.sum()), 'skin-piece faces', int(skin_set.sum()), 'of', len(T))
