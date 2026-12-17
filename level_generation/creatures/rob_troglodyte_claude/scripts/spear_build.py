#!/usr/bin/env python3
"""Troglodyte spear socket (coordinator 2026-12-11: "add the spear socket to the Troglodyte"; Maestro xm1214-1216 hold
a long spear in the right hand; the MM9 rig has no weapon socket and the right hand hangs open in every clip).

Writes a body GLB with:
- a joint node SOCKET ("Spear") under Bip02 R Hand: origin on the palm side of the proximal phalanges (grip x, palm
  surface + shaft radius), its +Y along the hand's knuckle axis times SIGN (the spear's tip side); appended to the skin
  with its inverse bind matrix (no vertex weights);
- the right wrist turned: a constant twist about the forearm's own axis (FORE deg) and about the hand's finger axis
  (local x, HAND deg), the same offset on the rest pose and every rotation key of every clip (spear_search.py picked
  the total turn: the shaft then clears the body in most frames and leans forward in Standing);
- the right fingers closed round the shaft: constant flexion offsets per segment about the hand's knuckle axis
  (expressed in each segment's rest frame), found per finger by a grid search on the Standing 0 s joints so that the
  middle and distal joints and the claw tip lie at shaft radius + FINGER_R from the shaft axis (curl json, or searched).
Rotation keys that several channels share are split first, so each edit touches one channel. Nothing else changes.
And a prop GLB: the installed Xeen orc spear (assets_source/worlds/xeen/models/xeen_orc_spear.glb, copied, never
edited), uniformly scaled to LENGTH and moved so the point GRIP of its length (from the butt) is the origin; every LOD.

Usage: spear_build.py <body in> <body out> <spear out> <params json>
params: {"fore": deg, "hand": deg, "sign": -1|1, "grip": 0.3, "length": 1.5, "thick": 1.6, "grip_x": -0.05,
         "finger_r": 0.012, "freeze_fingers": true, "curl": null | {"1": [a1, a2, a3], ...},
         "curl_mode": "surface" (solve the curl on the finger skin: segments touching the shaft, no sinking; the
         grip audit 2026-12-11), "centre": [x, 0, z] (kept with a fixed curl or the surface solve)}
freeze_fingers also holds Standing's finger joint translations in every clip.
centre: the shaft axis in hand local; with curl_mode surface or a fixed curl, P["centre"] is used when given."""
import copy
import itertools
import json
import sys
from pathlib import Path

import numpy as np

from glb import Glb

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402

REPO = Path(__file__).resolve().parents[4]
SPEAR = REPO / 'assets_source/worlds/xeen/models/xeen_orc_spear.glb'
SHAFT_R = 0.0152                                   # the Xeen spear's shaft radius (octagon), its own units
SOCKET = 'Spear'
HAND, FORE = 'Bip02 R Hand', 'Bip02 R Forearm'
FINGERS = ['1', '2', '3']                                     # Finger0 carries no vertices

src, dst, spear_out, pj = sys.argv[1:5]
P = json.load(open(pj))
P.setdefault('thick', 1.0)                         # shaft (and head) width scale on top of the length scale
P['radius'] = SHAFT_R * P['length'] / 1.8487 * P['thick']      # 1.8487: the Xeen spear's butt-to-tip length


def qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qaxis(axis, deg):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    h = np.radians(deg) / 2
    return np.append(axis * np.sin(h), np.cos(h))


def seg_names(f):
    return [f'Bip02 R Finger{f}', f'Bip02 R Finger{f}1', f'Bip02 R Finger{f}2']


# ---- measure on the input (rest pose and Standing 0 s)
pg = glb_pose.Glb(Path(src))
model = glb_pose.Model(pg)
names = [n.get('name') for n in pg.json['nodes']]
idx = {n: i for i, n in enumerate(names)}
rest_w = model.world({})


def offsets_world(off):
    """Standing 0 s world matrices with local rotation offsets {node: quat} post-multiplied."""
    local = model.sample('Standing', 0.0)
    for node, q in off.items():
        trs = local.setdefault(node, [part.copy() for part in model.rest[node]])
        trs[1] = qmul(trs[1], q)
    return model.world(local)


fore_axis = np.array(pg.json['nodes'][idx[HAND]].get('translation'), float)     # forearm local: towards the hand
hand_axis = np.array([-1.0, 0.0, 0.0])        # hand local -x: towards the fingers (the forearm's twist axis too)
off = {idx[FORE]: qaxis(fore_axis, P['fore']), idx[HAND]: qaxis(hand_axis, P['hand'])}

# palm surface at the grip: hand-dominated vertices near grip x, in hand local at Standing 0 s (twisted)
w0 = offsets_world(off)
H = w0[idx[HAND]]
pr = model.primitives[0]
jn = [names[j] for j in model.joints]
dom = np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))])
sp = model.skinned_positions(w0)[0][0]
loc = (np.linalg.inv(H) @ np.c_[sp, np.ones(len(sp))].T).T[:, :3]
band = (dom == HAND) & (np.abs(loc[:, 0] - P['grip_x']) < 0.02) & (np.abs(loc[:, 1]) < 0.05)
palm_z = float(P['palm_z']) if P.get('palm_z') is not None else float(np.percentile(loc[band, 2], 95))
centre = np.array(P['centre'] if (P.get('curl') or P.get('curl_mode') == 'surface') and P.get('centre') else [P['grip_x'], 0.0, palm_z + P['radius']])  # a fixed curl keeps its centre
print(f'palm surface z {palm_z:+.4f} (hand vertices {int(band.sum())}); grip centre {np.round(centre, 4).tolist()}')

# knuckle axis (hand local y) in each finger segment's rest frame
seg_axes = {}
for f in FINGERS:
    for s in seg_names(f):
        r = rest_w[idx[s]][:3, :3]
        r = r / np.linalg.norm(r, axis=0)
        h = rest_w[idx[HAND]][:3, :3]
        h = h / np.linalg.norm(h, axis=0)
        seg_axes[s] = r.T @ h[:, 1]

# claw tip of each finger: the vertex of its last segment farthest from that joint (rest pose, segment local)
tips = {}
sp_rest = model.skinned_positions(rest_w)[0][0]
for f in FINGERS:
    last = seg_names(f)[-1]
    v = np.where(dom == last)[0]
    wl = np.linalg.inv(rest_w[idx[last]])
    lv = (wl @ np.c_[sp_rest[v], np.ones(len(v))].T).T[:, :3]
    tips[f] = lv[np.argmax(np.linalg.norm(lv, axis=1))]


def rot3(axis, deg):
    """(n, 3, 3) rotations about one axis for an array of angles."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    a = np.radians(np.asarray(deg, float))[:, None, None]
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * (k @ k)


# Standing 0 s chain of each finger relative to the (twisted) hand: the finger's own offsets post-multiply its local
# rotation, so the chain is T0 R(a0) L1 R(a1) L2 R(a2); points: joint 1, joint 2 and the claw tip, hand local.
CHAIN = {}
hi0 = np.linalg.inv(w0[idx[HAND]])
for f in FINGERS:
    s = seg_names(f)
    CHAIN[f] = (hi0 @ w0[idx[s[0]]], np.linalg.inv(w0[idx[s[0]]]) @ w0[idx[s[1]]],
                np.linalg.inv(w0[idx[s[1]]]) @ w0[idx[s[2]]])
GRID = np.array(list(itertools.product(range(-10, 91, 5), range(0, 131, 10),
                                     range(0, int(P.get('max_distal', 150)) + 1, 10))), float)


def chain_mats(f, grid):
    """(m0, m1, m2): each segment's frame in hand local for every curl row of grid."""
    t0, l1, l2 = CHAIN[f]
    s = seg_names(f)
    r0, r1, r2 = (rot3(seg_axes[n], grid[:, i]) for i, n in enumerate(s))

    def comp(m, r):
        out = np.broadcast_to(m, (len(grid), 4, 4)).copy()
        out[:, :3, :3] = out[:, :3, :3] @ r
        return out
    m0 = comp(t0, r0)
    m1 = comp(m0 @ l1, r1)
    m2 = comp(m1 @ l2, r2)
    return m0, m1, m2


def chain_points(f, grid):
    t0, l1, l2 = CHAIN[f]
    s = seg_names(f)
    r0, r1, r2 = (rot3(seg_axes[n], grid[:, i]) for i, n in enumerate(s))

    def comp(m, r):                       # (n,4,4) = m @ [r 0; 0 1]
        out = np.broadcast_to(m, (len(grid), 4, 4)).copy()
        out[:, :3, :3] = out[:, :3, :3] @ r
        return out
    m0 = comp(t0, r0)
    m1 = comp(m0 @ l1, r1)
    m2 = comp(m1 @ l2, r2)
    tip = (m2 @ np.append(tips[f], 1))[:, :3]
    return np.stack([m1[:, :3, 3], m2[:, :3, 3], tip], 1), m0[:, :3, 3]


target = P['radius'] + P['finger_r']
curl = P.get('curl')
if not curl and P.get('curl_mode') != 'surface':
    pts_all = {f: chain_points(f, GRID) for f in FINGERS}
    best = None
    for cx in np.arange(-0.03, -0.1501, -0.01):
        for cz in np.arange(palm_z + P['radius'], 0.0801, 0.005):
            total, pick = 0.0, {}
            for f in FINGERS:
                pts, root = pts_all[f]
                d = np.hypot(pts[..., 0] - cx, pts[..., 2] - cz)
                d0 = np.hypot(root[:, 0] - cx, root[:, 2] - cz)
                cost = ((d - target) ** 2).sum(1) + 10 * (np.clip(target - 0.004 - d, 0, None) ** 2).sum(1) \
                    + 10 * np.clip(target - 0.004 - d0, 0, None) ** 2
                k = int(np.argmin(cost))
                total += float(cost[k])
                pick[f] = (GRID[k].astype(int).tolist(), d[k])
            if best is None or total < best[0]:
                best = (total, cx, cz, pick)
    _, cx, cz, pick = best
    centre = np.array([round(cx, 4), 0.0, round(cz, 4)])
    print(f'grip centre searched: {centre.tolist()} (cost {best[0] * 1e6:.0f} mm2)')
    curl = {}
    for f in FINGERS:
        curl[f] = pick[f][0]
        print(f'finger {f}: curl {pick[f][0]} distances {np.round(pick[f][1] * 1000, 1).tolist()} mm (target '
              f'{target * 1000:.0f})')
if P.get('curl_mode') == 'surface':
    # grip audit (2026-12-11): the joint-point solve left the finger SKIN 1.2 cm inside the shaft. Solve on the skin:
    # each segment's own vertices (rigid on their dominant bone, segment local from the rest pose) posed by the
    # candidate curl; the middle and distal segments' nearest skin should touch the shaft surface (+ CONTACT), no
    # vertex of the finger deeper than SINK_OK inside it.
    CONTACT, SINK_OK, WRAP_MIN = 0.001, 0.002, float(P.get('wrap_min', 120))
    R = P['radius']
    cx, cz = centre[0], centre[2]
    segv = {}
    for f in FINGERS:
        for sname in seg_names(f):
            v = np.where(dom == sname)[0]
            wl = np.linalg.inv(rest_w[idx[sname]])
            segv[sname] = (wl @ np.c_[sp_rest[v], np.ones(len(v))].T)          # (4, n) segment local
    curl, report = {}, {}
    for f in FINGERS:
        ms = chain_mats(f, GRID)
        dists = []
        for k, sname in enumerate(seg_names(f)):
            pts = np.einsum('nij,jv->niv', ms[k], segv[sname])[:, :3]          # (n, 3, v) hand local
            dists.append(np.hypot(pts[:, 0] - cx, pts[:, 2] - cz))            # (n, v)
        dmin = np.stack([d.min(1) for d in dists], 1)                         # (n, 3)
        allmin = np.concatenate(dists, 1).min(1)
        sink = np.clip(R - allmin, 0, None)
        # wrap: the angle the chain (root joint, middle and distal joints, claw tip) turns round the shaft axis; the
        # grip audit gates index to ring at >= 100 deg
        tip = np.einsum('nij,j->ni', ms[2], np.append(tips[f], 1))[:, :3]
        chain = np.stack([ms[0][:, :3, 3], ms[1][:, :3, 3], ms[2][:, :3, 3], tip], 1)
        ang = np.unwrap(np.arctan2(chain[..., 2] - cz, chain[..., 0] - cx), axis=1)
        wrap = np.degrees(np.abs(ang[:, -1] - ang[:, 0]))
        cost = ((dmin[:, 1] - R - CONTACT) ** 2 + (dmin[:, 2] - R - CONTACT) ** 2
                + 0.25 * np.clip(dmin[:, 0] - R - 0.01, 0, None) ** 2
                + 50 * np.clip(sink - SINK_OK, 0, None) ** 2
                + 1e-7 * np.clip(WRAP_MIN - wrap, 0, None) ** 2)
        k = int(np.argmin(cost))
        curl[f] = GRID[k].astype(int).tolist()
        report[f] = {'curl': curl[f], 'seg_gap_mm': np.round((dmin[k] - R) * 1000, 1).tolist(),
                     'sink_mm': round(float(sink[k]) * 1000, 1), 'wrap_deg': round(float(wrap[k]), 1)}
        print(f'finger {f} (surface): curl {curl[f]} segment skin gaps {report[f]["seg_gap_mm"]} mm, '
              f'sink {report[f]["sink_mm"]} mm, wrap {report[f]["wrap_deg"]} deg')
    P['surface_report'] = report
for f in FINGERS:
    for s, a in zip(seg_names(f), curl[f]):
        off[idx[s]] = qaxis(seg_axes[s], a)

FROZEN = {}
FROZEN_T = {}     # Standing's finger translations (Backpedal's own move the joints 4 mm)
if P.get("freeze_fingers"):
    st = model.sample("Standing", 0.0)
    for f in FINGERS:
        for s in seg_names(f):
            FROZEN[idx[s]] = (st[idx[s]] if idx[s] in st else model.rest[idx[s]])[1].copy()
            FROZEN_T[idx[s]] = (st[idx[s]] if idx[s] in st else model.rest[idx[s]])[0].copy()

# ---- write the body
g = Glb(src)
doc = g.doc
seen = set()
edited = 0
for anim in doc['animations']:
    for ch in anim['channels']:
        node = ch['target']['node']
        if ch['target']['path'] == 'translation' and node in FROZEN_T:
            sampler = anim['samplers'][ch['sampler']]
            ai = sampler['output']
            if ai in seen:
                doc['accessors'].append(copy.deepcopy(doc['accessors'][ai]))
                sampler['output'] = ai = len(doc['accessors']) - 1
            seen.add(ai)
            keys = g.accessor(ai).astype(np.float64)
            keys[:] = FROZEN_T[node]
            g.set_accessor(ai, keys.astype(np.float32))
            continue
        if ch['target']['path'] != 'rotation' or node not in off:
            continue
        sampler = anim['samplers'][ch['sampler']]
        ai = sampler['output']
        if ai in seen:                                       # shared output: give this channel its own accessor
            doc['accessors'].append(copy.deepcopy(doc['accessors'][ai]))
            sampler['output'] = ai = len(doc['accessors']) - 1
        seen.add(ai)
        keys = g.accessor(ai).astype(np.float64)
        if P.get('freeze_fingers') and node in FROZEN:
            # the clip's own finger motion (Aware, Taunt open the claw) would open the grip: hold Standing's pose
            keys[:] = FROZEN[node]
        keys = np.array([qmul(k / np.linalg.norm(k), off[node]) for k in keys])
        g.set_accessor(ai, keys.astype(np.float32))
        edited += 1
for node, q in off.items():
    n = doc['nodes'][node]
    base_q = FROZEN[node] if node in FROZEN else np.array(n.get('rotation', [0, 0, 0, 1]), float)
    n['rotation'] = qmul(base_q, q).tolist()
print('rotation channels edited', edited, 'nodes', len(off))

sock = {'name': SOCKET, 'translation': centre.tolist(),
        'rotation': [0.0, 0.0, 0.0, 1.0] if P['sign'] > 0 else [0.0, 0.0, 1.0, 0.0]}
doc['nodes'].append(sock)
si = len(doc['nodes']) - 1
doc['nodes'][idx[HAND]].setdefault('children', []).append(si)
skin = doc['skins'][0]
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4)
skin['joints'].append(si)
g.save(dst)                                                  # rest world of the socket from the written file
pw = glb_pose.Model(glb_pose.Glb(Path(dst))).world({})
g = Glb(dst)
skin = g.doc['skins'][0]
ibm = np.concatenate([ibm, np.linalg.inv(pw[si]).T[None]], 0)                 # glTF column-major
doc_ibm = skin['inverseBindMatrices']
g.set_accessor(doc_ibm, ibm.reshape(-1, 16).astype(np.float32))
g.doc['accessors'][doc_ibm]['type'] = 'MAT4'
g.save(dst)
print('WROTE', dst, 'socket node', si, 'centre', np.round(centre, 4).tolist())

# ---- the spear prop
s = Glb(str(SPEAR))
pts = np.concatenate([s.accessor(p['attributes']['POSITION']) for m in s.doc['meshes'] for p in m['primitives']])
butt, tip = float(pts[:, 1].min()), float(pts[:, 1].max())
k = P['length'] / (tip - butt)
y0 = butt + P['grip'] * (tip - butt)
for m in s.doc['meshes']:
    for p in m['primitives']:
        a = s.accessor(p['attributes']['POSITION']).astype(np.float64)
        a[:, 1] -= y0
        sc = np.array([P['thick'], 1.0, P['thick']])
        s.set_accessor(p['attributes']['POSITION'], (a * k * sc).astype(np.float32))
        if 'NORMAL' in p['attributes'] and P['thick'] != 1.0:                    # inverse-transpose of the scale
            n = s.accessor(p['attributes']['NORMAL']).astype(np.float64) / sc
            s.set_accessor(p['attributes']['NORMAL'], (n / np.linalg.norm(n, axis=1, keepdims=True)).astype(np.float32))
s.doc.setdefault('asset', {})['extras'] = {'openyamm_source': 'assets_source/worlds/xeen/models/xeen_orc_spear.glb',
                                           'scale': k, 'grip_from_butt': P['grip']}
s.save(spear_out)
print('WROTE', spear_out, f'scale {k:.4f} length {P["length"]} grip {P["grip"]}')
json.dump({**P, 'curl': curl, 'centre': centre.tolist(), 'palm_z': palm_z}, open(dst + '.json', 'w'), indent=1)
