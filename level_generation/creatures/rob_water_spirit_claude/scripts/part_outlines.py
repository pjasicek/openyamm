"""Outlines of the variant's flat parts, read from the tier masters through the body fits (work/fit/<t>_<view>.json):
each part is the master's alpha inside a model-space box, minus the cut body's projection (dilated), except where the
part is to hide behind the head (fans: the head's own area inside the box is kept, so the fan is whole behind it).
The largest component is traced (Moore boundary), simplified (Douglas-Peucker, 1.5 px) and mapped to model
coordinates (glTF: +X left, +Y up, +Z forward) in the part's plane.
Usage: part_outlines.py <body glb> <out json> <overlay png>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose as gp  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
glb, out_json, overlay = sys.argv[1:4]
m = gp.Model(gp.Glb(glb))
P = np.concatenate([p['positions'] for p in m.primitives])
T = np.concatenate([p['triangles'] + sum(len(q['positions']) for q in m.primitives[:i])
                    for i, p in enumerate(m.primitives)])

# part: tier, view, box (model coords: (axis lo, hi), (y lo, hi)), keep the head's area inside the box, joint
PARTS = [
    ('crest', 'a', 'side', (-0.35, 0.25), (1.55, 2.2), False, 'Head'),
    ('fluke', 'a', 'side', (-9.0, -1.0), (0.0, 1.0), False, 'Tail'),
    ('crown', 'b', 'front', (-0.6, 0.6), (1.45, 2.3), True, 'Head'),
    ('fluke', 'b', 'side', (-9.0, -1.0), (0.0, 1.0), False, 'Tail'),
    ('hood', 'c', 'front', (-0.8, 0.8), (1.3, 2.4), True, 'Head'),
    ('fluke', 'c', 'side', (-9.0, -1.0), (0.0, 1.0), False, 'Tail'),
]


def master(t, view):
    d = HERE / 'references_hd' / ('' if t == 'a' else f'tier_{t}')
    return d / ('03_left.png' if view == 'side' else '01_front.png')


def raster(fit, W, H, sel=None):
    hax = 2 if fit['view'] == 'side' else 0
    u = fit['dx'] + fit['sign'] * fit['scale'] * P[:, hax]
    v = fit['dy'] - fit['scale'] * P[:, 1]
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    for t in T:
        if sel is not None and not sel[t].all():
            continue
        d.polygon([(u[i], v[i]) for i in t], fill=255)
    return np.asarray(img) > 0


def trace(mask):
    """Moore-neighbour boundary of the mask's single component, as (row, col) points."""
    ys, xs = np.nonzero(mask)
    start = (ys.min(), xs[ys == ys.min()].min())
    nb = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    pts, cur, back = [start], start, 6
    for _ in range(200000):
        for k in range(8):
            d = (back + 1 + k) % 8
            r, c = cur[0] + nb[d][0], cur[1] + nb[d][1]
            if 0 <= r < mask.shape[0] and 0 <= c < mask.shape[1] and mask[r, c]:
                cur, back = (r, c), (d + 4) % 8
                break
        if cur == start:
            break
        pts.append(cur)
    return np.array(pts, float)


def rdp(p, eps):
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    ab = b - a
    n = np.linalg.norm(ab)
    q = p - a
    d = np.abs(ab[0] * q[:, 1] - ab[1] * q[:, 0]) / n if n > 0 else np.linalg.norm(q, axis=1)
    i = int(np.argmax(d))
    if d[i] > eps:
        return np.vstack([rdp(p[:i + 1], eps)[:-1], rdp(p[i:], eps)])
    return np.array([a, b])


res, ovs = [], []
for name, t, view, (a0, a1), (y0, y1), keep_head, joint in PARTS:
    fit = json.load(open(HERE / 'work' / 'fit' / f'{t}_{view}.json'))
    A = np.asarray(Image.open(master(t, view)).convert('RGBA'))[..., 3] > 16
    H, W = A.shape
    s, sg = fit['scale'], fit['sign']
    xs = sorted([fit['dx'] + sg * s * a0, fit['dx'] + sg * s * a1])
    rows = sorted([fit['dy'] - s * y1, fit['dy'] - s * y0])
    box = np.zeros_like(A)
    box[max(int(rows[0]), 0):int(rows[1]), max(int(xs[0]), 0):int(xs[1])] = True
    if name == 'fluke':   # only past the model's tail tip (the master's tail is a little thicker than the model's)
        box[:, :int(fit['dx'] + sg * s * (P[:, 2].min() + 0.06))] = False
    body = ndi.binary_dilation(raster(fit, W, H), iterations=16 if name == 'crest' else 3)
    part = A & box & ~body
    if keep_head:   # a fan behind the head: fill its middle (the head's area above the neck, model y 1.58)
        part = ndi.binary_closing(part | (A & box & body & (np.arange(H)[:, None] < fit['dy'] - s * 1.58)),
                                  iterations=4)
    lab, n = ndi.label(part)
    if n == 0:
        print('PART', name, t, 'nothing found')
        continue
    sizes = ndi.sum(part, lab, range(1, n + 1))
    if name == 'crest':   # the fin standing on the scalp: the component reaching highest
        tops = [np.nonzero(lab == k)[0].min() for k in range(1, n + 1)]
        keep = [int(np.argmin(tops)) + 1]
    else:
        keep = [int(np.argmax(sizes)) + 1]
    for k in keep:
        comp = ndi.binary_fill_holes(lab == k)
        # overlap into the body so the part is rooted (4 px dilation toward the body only)
        comp = comp | (ndi.binary_dilation(comp, iterations=20 if name == 'crest' else 4) & body & A)
        pts = rdp(trace(comp), 1.5)
        u, v = pts[:, 1], pts[:, 0]
        coord = (u - fit['dx']) / (sg * s)
        y = (fit['dy'] - v) / s
        res.append({'part': name, 'tier': t, 'view': view, 'joint': joint,
                    'plane_axis': 'x' if view == 'side' else 'z',
                    'axis': 'z' if view == 'side' else 'x',
                    'points': np.stack([coord, y], 1).round(4).tolist(), 'pixels': int(comp.sum())})
        print('PART', name, t, view, 'points', len(pts), 'pixels', int(comp.sum()),
              f'span {coord.min():.2f}..{coord.max():.2f} y {y.min():.2f}..{y.max():.2f}')
        ov = np.zeros((H, W, 3), np.uint8)
        ov[A] = (80, 80, 80)
        ov[body & A] = (60, 90, 140)
        ov[comp] = (240, 150, 40)
        im = Image.fromarray(ov)
        ImageDraw.Draw(im).line([tuple(p) for p in pts[:, ::-1]] + [tuple(pts[0, ::-1])], fill=(255, 255, 255), width=3)
        im.thumbnail((480, 480))
        ovs.append(im)
json.dump(res, open(out_json, 'w'), indent=1)
sheet = Image.new('RGB', (480 * min(len(ovs), 4), 480 * ((len(ovs) + 3) // 4)), (30, 30, 30))
for i, im in enumerate(ovs):
    sheet.paste(im, ((i % 4) * 480, (i // 4) * 480))
sheet.save(overlay)
print('OUTLINES', len(res), '->', out_json)
