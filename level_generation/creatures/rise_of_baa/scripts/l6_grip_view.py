#!/usr/bin/env python3
"""Lane L6 grip fixes: flat-shaded orthographic close-ups of a hand on its held prop, from a review-viewer GLB (the
prop merged rigid on its socket joint) or a body GLB plus --prop/--socket. Draws LOD0 skin triangles near the hand
(within --radius of the hand-and-finger skin centroid; triangles over --max-tri cm2, the sleeve flaps, left out
unless --keep-sleeve) and the prop's triangles near the hand.
Views:
  --frame world: front (camera on +Z looking -Z, the model faces +Z), left side (camera on +X), below (camera under
                 the hand looking up), back (camera on -Z);
  --frame grip:  along the handle (u), from the palm side, from the back of the hand, from the side (u x p),
                 with u = the prop's principal axis (all its vertices, as the gate) and p = the mesh palm normal (fingers' distal minus
                 proximal skin centroid, off u).
Colour: by dominant joint (hand tan, thumb pink, index yellow, middle green, ring blue, little purple) or --plain
(skin one tone). Rows: one per --frames entry "Clip:t,...". Labels on each tile.
Usage: l6_grip_view.py <glb> <side L|R> <out png> --frames "Standing:0,Walking:0.4" [--frame world|grip]
       [--prop glb --socket name] [--prop-node name] [--size 300] [--span 0.2] [--plain] [--title text]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('side')
ap.add_argument('out')
ap.add_argument('--frames', required=True)
ap.add_argument('--frame', default='world', choices=['world', 'grip'])
ap.add_argument('--prop')
ap.add_argument('--socket')
ap.add_argument('--prop-node', default='', help='viewer GLB: the joint the prop is merged on (its dominant joint)')
ap.add_argument('--size', type=int, default=300)
ap.add_argument('--span', type=float, default=0.2)
ap.add_argument('--radius', type=float, default=0.13)
ap.add_argument('--max-tri', type=float, default=4.0)
ap.add_argument('--keep-sleeve', action='store_true')
ap.add_argument('--centre-joint', default='', help='centre the views on this joint world origin (same framing for builds whose skin differs)')
ap.add_argument('--plain', action='store_true')
ap.add_argument('--title', default='')
a = ap.parse_args()
g = Glb(a.glb)
m = Model(g)
s = a.side
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pr_i = next(k for k, p in enumerate(m.primitives) if p['skinned'])
# the LOD0 node's primitives (a viewer GLB carries the prop as extra primitives of that mesh), concatenated
prims = [k for k, p in enumerate(m.primitives) if p['skinned'] and p['node'] == m.primitives[pr_i]['node']]
_offs = np.cumsum([0] + [len(m.primitives[k]['positions']) for k in prims])
T0 = np.concatenate([m.primitives[k]['triangles'] + o for k, o in zip(prims, _offs)])
dom = np.array([jn[j] for k in prims for j in
                m.primitives[k]['joints'][np.arange(len(m.primitives[k]['positions'])), m.primitives[k]['weights'].argmax(1)]])
hues = {'0': (235, 120, 150), '1': (240, 200, 80), '2': (120, 220, 120), '3': (100, 170, 240), '4': (200, 120, 240)}
fp = f'B_{s}_Finger'
is_hand = dom == f'B_{s}_Hand'
is_f = np.char.startswith(dom.astype(str), fp)
is_prop = (dom == a.prop_node) if a.prop_node else np.zeros(len(dom), bool)
col = np.tile([130.0, 130, 130], (len(dom), 1))
col[is_hand] = (200, 160, 130)
for k in np.flatnonzero(is_f):
    col[k] = (200, 160, 130) if a.plain else hues[dom[k][len(fp)]]
col[is_prop] = (150, 165, 180)
if a.plain:
    col[is_hand] = (200, 160, 130)
prop_mesh = None
if a.prop:
    pg = Glb(a.prop)
    pv = [pg.accessor(pr['attributes']['POSITION']).astype(float) for pr in pg.json['meshes'][0]['primitives']]
    pt = [pg.accessor(pr['indices']).astype(int).reshape(-1, 3) for pr in pg.json['meshes'][0]['primitives']]
    off = np.cumsum([0] + [len(v) for v in pv])
    prop_mesh = (np.concatenate(pv), np.concatenate([t + o for t, o in zip(pt, off)]))


def tri_area(P, T):
    return 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)


def raster(img, zb, X, T, C, S, sc, zclip=1e9):
    px = X[:, 0] * sc + S / 2
    py = S / 2 - X[:, 1] * sc
    for t in T:
        xs, ys, zs = px[t], py[t], X[t, 2]
        n = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])
        shade = 0.3 + 0.7 * abs(n[2]) / max(np.linalg.norm(n), 1e-12)
        x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), S - 1))
        y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), S - 1))
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-9:
            continue
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        w2 = 1 - w0 - w1
        ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
        ins &= np.abs(z) < zclip                  # depth slab: the prop beyond the hand (a staff head) is cut away
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        upd = ins & (z > sub)
        sub[upd] = z[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = np.clip(C[t].mean(0) * shade, 0, 255).astype(np.uint8)


frames = [f.split(':') for f in a.frames.split(',')]
S = a.size
views_world = [('front', np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.0]])),
               ('left side', np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0.0]])),
               ('below', np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]])),
               ('back', np.array([[-1, 0, 0], [0, 1, 0], [0, 0, -1.0]]))]
nv = 4
sheet = Image.new('RGB', (S * nv, (S + 18) * len(frames) + (22 if a.title else 0)), (30, 30, 30))
top = 22 if a.title else 0
if a.title:
    ImageDraw.Draw(sheet).text((6, 5), a.title, fill=(255, 255, 255))
for ri, (clip, t) in enumerate(frames):
    W = m.world(m.sample(clip, float(t)))
    _sp = m.skinned_positions(W)
    P = np.concatenate([_sp[k][0] for k in prims])
    hs = is_hand | is_f
    cen = P[is_f].mean(0) if is_f.any() else P[is_hand].mean(0)
    if a.centre_joint:
        cen = W[[n.get('name') for n in g.json['nodes']].index(a.centre_joint)][:3, 3]
    near = np.linalg.norm(P - cen, axis=1) < a.radius
    body_t = T0[(near[T0].all(1)) & (hs[T0].any(1) | is_prop[T0].any(1) | True)]
    body_t = body_t[~is_prop[body_t].any(1)]
    if not a.keep_sleeve:
        body_t = body_t[(tri_area(P, body_t) * 1e4 < a.max_tri) | is_prop[body_t].any(1)]
    items = [(P, body_t, col)]
    if a.prop_node:
        pt_ = T0[is_prop[T0].all(1)]
        items.append((P, pt_, col))
        PP = P[is_prop]
    elif prop_mesh is not None:
        Sm = W[ni[a.socket]]
        PP = prop_mesh[0] @ Sm[:3, :3].T + Sm[:3, 3]
        items.append((PP, prop_mesh[1], np.tile([150.0, 165, 180], (len(PP), 1))))
    else:
        PP = None
    if a.frame == 'grip' and PP is not None:
        q = PP                                   # the whole prop (as the gate): a long shaft has no vertices near the hand
        u = np.linalg.svd(q - q.mean(0))[2][0]
        if u[1] < 0:
            u = -u
        fidx = lambda f: P[dom == f].mean(0) if (dom == f).any() else None  # noqa: E731
        pv = np.zeros(3)
        for i in (1, 2, 3, 4):
            pd, pp = fidx(f'{fp}{i}2'), fidx(f'{fp}{i}')
            if pd is not None and pp is not None:
                pv += pd - pp
        pv -= u * (pv @ u)
        pn = pv / max(np.linalg.norm(pv), 1e-9)
        e = np.cross(u, pn)
        views = [('along handle', np.stack([e, pn, u])), ('palm side', np.stack([e, u, pn])),
                 ('back of hand', np.stack([-e, u, -pn])), ('thumb side', np.stack([pn, u, e]))]
    else:
        views = views_world
    for vi, (vn, R) in enumerate(views):
        img = np.full((S, S, 3), (92, 95, 101), np.uint8)
        zb = np.full((S, S), -1e9)
        sc = S / a.span
        for Pw, Tt, C in items:
            X = (Pw - cen) @ R.T
            keep = np.abs(X[Tt][:, :, :2]).min((1, 2)) < a.span * 0.75     # long shaft triangles stay (clipped)
            raster(img, zb, X, Tt[keep], C, S, sc, a.span * 0.5 if vn == "along handle" else 1e9)
        im = Image.fromarray(img)
        ImageDraw.Draw(im).text((5, 4), f'{clip} {float(t):.3f}s  {vn}', fill=(255, 255, 0))
        sheet.paste(im, (vi * S, top + ri * (S + 18) + 18))
sheet.save(a.out)
print('wrote', a.out)
