#!/usr/bin/env python3
"""Grip gate and close-up sheet for a held prop (coordinator 2026-12-11, after the devil's whip lay across the back of
the hand): on a review-viewer GLB (the prop merged as vertices rigid on its joint), every clip at 48 fps.

Per frame, in the hand's frame:
- palm normal p: fixed in hand-local space from Standing at 0 s (the fingers closed on the handle): the sum over
  fingers 1-4 of (distal - proximal phalanx centroid) across the hand axis (hand joint -> finger roots), then made
  normal to the handle axis per frame;
- handle: the prop's surface points (each triangle sampled on an 8-step barycentric grid) within REACH of the fist
  centroid (hand and finger vertices); its axis: the whole prop's long axis (PCA);
- back excess (mm): how far a handle vertex rises above the back of the closed hand: per 5 mm cell of the plane
  across p whose eight neighbours also hold hand or finger 1-4 surface points (sampled as the handle's; not the thumb) (the fist's inside, not its rim where the handle
  leaves it), the highest of them along -p (3x3 cells); handle surface points (each handle triangle sampled on an
  8-step barycentric grid) more than 1 mm above it are counted (back points) and drawn red. Must be 0;
- channel: the handle axis's closest point to the hand centroid lies on the palm side (along +p), mm;
- wrap: per finger the angle round the handle axis its vertices cover within WRAP_R of the axis (deg); thumb gap:
  the thumb's nearest vertex to the handle surface (mm).
Writes <out>.json (per clip worst rows) and <out>.png: per clip two rows (0 s and the frame with the worst back
excess, else mid clip), four views in the hand's frame (back of the hand, palm, fingers and thumb, from the pommel up), software-rasterised
orthographic close-ups of the hand region: body grey, fingers tan, prop handle orange, other prop steel, handle
vertices over the back of the hand red.

Usage: grip_sheet.py <viewer glb> <out prefix> --hand B_R_Hand --prop Sword --finger B_R_Finger [--facing +z]
Copy of rob_crusader_claude/scripts/grip_sheet.py (L7) for the devil's whip (coordinator 2026-12-11). One change:
--fingers names the five chains (thumb first) by prefix, for skeletons whose fingers are not <finger>0..4 (the devil's
grafted MPFB hand: Bip01 R Thumb1-3 .. Pinky1-3; proximal = <prefix>1, distal = <prefix>3). The prop joint is the
whip's handle bone (Whip_Grip); the lash on Whip01..24 is not part of the prop."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('out')
ap.add_argument('--hand', default='B_R_Hand')
ap.add_argument('--prop', default='Sword')
ap.add_argument('--finger', default='B_R_Finger')
ap.add_argument('--fingers', default=None, help='five comma-separated chain prefixes, thumb first')
ap.add_argument('--reach', type=float, default=0.075)
ap.add_argument('--size', type=int, default=240)
ap.add_argument('--span', type=float, default=0.26)
a = ap.parse_args()
REACH, WRAP_R = a.reach, 0.035

g = Glb(Path(a.glb))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
hand_j = jn.index(a.hand)
prop_j = jn.index(a.prop)
pos, tri, dom_all, prim_of = [], [], [], []
off = 0
for k, p in enumerate(m.primitives):
    if not p['skinned']:
        continue
    d = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
    pos.append(p['positions'])
    tri.append(p['triangles'] + off)
    dom_all.append(d)
    prim_of.append(k)
    off += len(p['positions'])
TRI = np.concatenate(tri)
DOM = np.concatenate(dom_all)
dname = np.array([jn[j] for j in DOM])
is_prop = DOM == prop_j
is_hand = DOM == hand_j
fing = {}
CHAINS = a.fingers.split(',') if a.fingers else [f'{a.finger}{f}' for f in range(5)]
PROX = [c + '1' for c in CHAINS] if a.fingers else CHAINS
DIST = [c + '3' for c in CHAINS] if a.fingers else [c + '2' for c in CHAINS]
for f in range(5):
    fing[f] = np.flatnonzero(np.char.startswith(dname.astype(str), CHAINS[f]))
is_finger = np.zeros(len(DOM), bool)
for ids in fing.values():
    is_finger[ids] = True
thumb_set = set(fing[0].tolist())
PROP_TRI = TRI[is_prop[TRI[:, 0]]]
_thumb = np.zeros(len(DOM), bool)
_thumb[fing[0]] = True
# the back of the hand: palm block and fingers 1-4 (a thumb folded under the handle is not the back of the hand)
FIST_TRI = TRI[(is_hand[TRI[:, 0]] | is_finger[TRI[:, 0]]) & ~_thumb[TRI[:, 0]]]
_n = 8
BARY = np.array([(i / _n, j / _n, 1 - (i + j) / _n) for i in range(_n + 1) for j in range(_n + 1 - i)])


def posed(clip, t):
    w = m.world(m.sample(clip, t))
    sp = m.skinned_positions(w)
    return np.concatenate([sp[k][0] for k in prim_of]), w


def hand_frame(w):
    return w[m.joints[hand_j]]


# palm normal in hand-local space from Standing at 0 s
P0, W0 = posed('Standing', 0.0)
H0 = hand_frame(W0)
Hinv = np.linalg.inv(H0)
loc = lambda P, Hi: (np.c_[P, np.ones(len(P))] @ Hi.T)[:, :3]   # noqa: E731
hand_c = P0[is_hand].mean(0)
roots = np.concatenate([P0[ids] for ids in fing.values()]).mean(0)
axis_h = roots - H0[:3, 3]
axis_h /= np.linalg.norm(axis_h)
# closed fingers curl into the palm: proximal -> distal phalanx centroids of fingers 1-4, across the hand axis
pv = np.zeros(3)
for f in range(1, 5):
    prox = P0[dname == PROX[f]]
    dist = P0[dname == DIST[f]]
    if len(prox) and len(dist):
        pv += dist.mean(0) - prox.mean(0)
pv -= axis_h * pv.dot(axis_h)
pv /= np.linalg.norm(pv)
p_local = Hinv[:3, :3] @ pv


def measure(P, W):
    H = hand_frame(W)
    hc = P[is_hand].mean(0)
    hv = P[is_hand]
    q_all = P[is_prop]
    fist = P[is_hand | is_finger].mean(0)          # the closed hand: palm and fingers
    # the handle's surface, not only its vertices: a long shaft triangle can cross the hand with no vertex near it
    qs = (P[PROP_TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
    qs = qs[np.linalg.norm(qs - fist, axis=1) < REACH]
    q = qs
    row = {'handle_points': int(len(q))}
    if len(q) < 8:
        row['error'] = 'no handle within reach'
        return row, None, hc, None, None, np.zeros((0, 3))
    qc = q.mean(0)
    u = np.linalg.svd(q_all - q_all.mean(0))[2][0]   # the whole prop's long axis (a guard near the hand skews a local PCA)
    p = H[:3, :3] @ p_local
    p -= u * p.dot(u)            # palm normal across the handle
    p /= np.linalg.norm(p)
    # back of the hand: highest hand vertex along -p; handle vertices lying over the hand across p
    # back of the closed hand (palm and fingers): per 5 mm cell of the plane across p, the fist's highest vertex
    # along -p (3x3 cells max); a handle vertex in a fist cell that rises above it lies over the back of the hand
    fv = (P[FIST_TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)   # the fist's surface
    e0 = np.cross(u, p)
    cell = lambda X: np.floor(np.c_[(X - hc) @ e0, (X - hc) @ u] / 0.005).astype(int)   # noqa: E731
    own = {}
    for c, h in zip(map(tuple, cell(fv)), (fv - hc) @ -p):
        own[c] = max(own.get(c, -1e9), h)
    top = {}      # interior cells only (all eight neighbours hold fist vertices): the handle leaving the fist is fine
    for (cx, cy) in own:
        ring = [own.get((cx + dx, cy + dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        if all(r is not None for r in ring):
            top[(cx, cy)] = max(ring)
    hq = (qs - hc) @ -p
    exc = np.array([hq[i] - top[c] if c in top else -1.0 for i, c in enumerate(map(tuple, cell(qs)))]) \
        if len(qs) else np.zeros(1) - 1
    bad_pts = qs[exc > 0.001] if len(qs) else np.zeros((0, 3))
    row['back_excess_mm'] = round(float(max(exc.max(), 0) * 1000), 1)
    row['back_vertices'] = int(len(bad_pts))
    closest = qc + u * (hc - qc).dot(u)
    row['channel_mm'] = round(float((closest - hc).dot(p) * 1000), 1)
    rad = np.percentile(np.linalg.norm((q - qc) - np.outer((q - qc) @ u, u), axis=1), 75)
    wraps = {}
    e1 = np.cross(u, p)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    for f, ids in fing.items():
        X = P[ids] - closest
        r = np.linalg.norm(X - np.outer(X @ u, u), axis=1)
        X = X[r < WRAP_R]
        if len(X) == 0:
            wraps[f] = 0
            continue
        ang = np.sort(np.degrees(np.arctan2(X @ e2, X @ e1)) % 360)
        gaps = np.diff(np.r_[ang, ang[0] + 360])
        wraps[f] = int(round(360 - gaps.max()))
    row['wrap_deg'] = wraps
    T = P[fing[0]] - closest
    tr = np.linalg.norm(T - np.outer(T @ u, u), axis=1)
    row['thumb_gap_mm'] = round(float(max(tr.min() - rad, 0) * 1000), 1)
    return row, p, hc, u, closest, bad_pts


def raster(P, centre, view, frame, bad_ids, S=a.size, span=a.span):
    """orthographic flat-shaded close-up in the hand's frame (u handle axis towards the blade/head, p palm normal,
    e across both, towards the fingers): 'back' (camera over the back of the hand), 'palm' (camera on the palm side),
    'fingers' (camera in front of the curled fingers and the thumb), 'pommel' (camera below the pommel, looking up
    the handle). Body other than the hand is hidden in every view but 'back'."""
    u, p, e = frame
    if view == 'back':
        R = np.array([e, u, -p])
    elif view == 'palm':
        R = np.array([-e, u, p])
    elif view == 'fingers':
        R = np.array([-p, u, e])
    else:
        R = np.array([e, p, -u])
    X = (P - centre) @ R.T
    sel = np.all(np.abs(X[TRI][:, :, :2]).max(1) < span * 0.75, axis=1) & \
        (np.linalg.norm(P[TRI].mean(1) - centre, axis=1) < span)
    if view != 'back':       # the gauntlet cuff and the forearm would hide the grip
        sel &= (DOM[TRI[:, 0]] == hand_j) | is_finger[TRI[:, 0]] | (DOM[TRI[:, 0]] == prop_j)
    T = TRI[sel]
    img = np.full((S, S, 3), (92, 95, 101), np.uint8)
    zb = np.full((S, S), -1e9)
    sc = S / span
    px = X[:, 0] * sc + S / 2
    py = S / 2 - X[:, 1] * sc
    n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    shade = 0.35 + 0.65 * np.abs(n[:, 2])
    for k, t in enumerate(T):
        d0 = DOM[t[0]]
        if d0 == prop_j:
            base = np.array([235, 140, 40]) if np.linalg.norm(P[t].mean(0) - FIST) < REACH else np.array([150, 160, 170])
        elif t[0] in thumb_set:
            base = np.array([235, 120, 150])
        elif is_finger[t[0]]:
            base = np.array([214, 176, 140])
        elif d0 == hand_j:
            base = np.array([190, 150, 120])
        else:
            base = np.array([140, 140, 140])
        xs, ys, zs = px[t], py[t], X[t, 2]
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
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        upd = inside & (z > sub)
        sub[upd] = z[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = (base * shade[k]).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for b in (np.asarray(bad_ids) - centre) @ R.T if len(bad_ids) else []:
        bx, by = b[0] * sc + S / 2, S / 2 - b[1] * sc
        d.ellipse([bx - 1.5, by - 1.5, bx + 1.5, by + 1.5], fill=(255, 0, 0))
    return im


VIEWS = ('back', 'palm', 'fingers', 'pommel')
report = {'glb': a.glb, 'hand': a.hand, 'prop': a.prop, 'palm_normal_local': p_local.round(4).tolist(), 'clips': {}}
rows_img = []
for clip in m.clips:
    times = m.clip_times(clip)
    dur = times[-1]
    ts = np.arange(0, dur + 1e-9, 1 / 48)
    rows = []
    for t in ts:
        P, W = posed(clip, float(t))
        row, *_ = measure(P, W)
        row['t'] = round(float(t), 4)
        rows.append(row)
    ok = [r for r in rows if 'error' not in r]
    worst_back = max(ok, key=lambda r: r['back_excess_mm']) if ok else rows[0]
    worst_thumb = max(ok, key=lambda r: r['thumb_gap_mm']) if ok else rows[0]
    min_wrap = {f: min(r['wrap_deg'][f] for r in ok) for f in range(5)} if ok else {}
    report['clips'][clip] = {'frames': len(rows), 'errors': len(rows) - len(ok),
                             'back_excess_mm_max': worst_back.get('back_excess_mm'), 'at': worst_back['t'],
                             'channel_mm_min': min((r['channel_mm'] for r in ok), default=None),
                             'thumb_gap_mm_max': worst_thumb.get('thumb_gap_mm'), 'thumb_at': worst_thumb['t'],
                             'wrap_deg_min': min_wrap}
    pick = worst_back if worst_back.get('back_excess_mm', 0) > 0 else None
    for t, why in ((0.0, '0 s'), (pick['t'], 'worst back') if pick else (round(dur / 2 * 48) / 48, 'mid clip')):
        P, W = posed(clip, float(t))
        row, p, hc, u, closest, bad = measure(P, W)
        if u is None:
            continue
        if u.dot(P[is_prop].mean(0) - hc) < 0:     # the handle axis points from the grip towards the blade/head
            u = -u
        e = np.cross(u, p)
        if e.dot(np.concatenate([P[ids] for ids in fing.values()]).mean(0) - W[m.joints[hand_j]][:3, 3]) < 0:
            e = -e
        FIST = P[is_hand | is_finger].mean(0)
        tiles = [raster(P, FIST, v, (u, p, e), bad) for v in VIEWS]
        strip = Image.new('RGB', (a.size * len(VIEWS) + 300, a.size), (40, 40, 40))
        for i, tile in enumerate(tiles):
            strip.paste(tile, (300 + i * a.size, 0))
        d = ImageDraw.Draw(strip)
        txt = [f'{clip} {why} t={t:.3f}s f={round(t * 48)}',
               f"back excess {row.get('back_excess_mm')} mm, {row.get('back_vertices')} points", f"channel {row.get('channel_mm')} mm",
               f"thumb gap {row.get('thumb_gap_mm')} mm", f"wrap {row.get('wrap_deg')}"]
        for i, s in enumerate(txt):
            d.text((8, 10 + 18 * i), s, fill=(255, 255, 255))
        rows_img.append(strip)
sheet = Image.new('RGB', (rows_img[0].width, sum(r.height for r in rows_img)), (0, 0, 0))
y = 0
for r in rows_img:
    sheet.paste(r, (0, y))
    y += r.height
hdr = Image.new('RGB', (sheet.width, 24), (20, 20, 20))
ImageDraw.Draw(hdr).text((8, 6), f'{Path(a.glb).name}: {a.prop} in {a.hand} - views: back of the hand | palm | fingers and thumb | from the pommel up; pink = thumb, orange = '
                         f'handle within {REACH * 100:.1f} cm, red = handle over the back of the hand', fill=(255, 255, 0))
out = Image.new('RGB', (sheet.width, sheet.height + 24))
out.paste(hdr, (0, 0))
out.paste(sheet, (0, 24))
out.save(a.out + '.png')
json.dump(report, open(a.out + '.json', 'w'), indent=1)
for clip, r in report['clips'].items():
    print(f"{clip:10s} back {r['back_excess_mm_max']} mm @{r['at']}  channel min {r['channel_mm_min']}  thumb gap max "
          f"{r['thumb_gap_mm_max']} @{r['thumb_at']}  wrap min {r['wrap_deg_min']}  errors {r['errors']}")
