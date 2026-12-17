"""Offline preview of the solved rider pose (no Blender): the solve's deltas skinned onto the check GLB's bind pose,
drawn as shaded triangle samples with a depth buffer, plus quick contact numbers.
Usage: python3 rider_preview.py <out prefix> [view ...] [--box=x0,x1,y0,y1,z0,z1] [--px=900]
Views: front (from -Y), right (from -X), left (+X), top, back, tq (front-right three-quarter), and any 'az,el' pair."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--'))
prefix = args[0]
views = args[1:] or ['front', 'right', 'tq']
PX = int(opts.get('px', 900))


def gl2bl(P):
    P = np.asarray(P, float)
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)


g = Glb(str(N / 'export' / 'check' / 'rider_v1_check.glb'))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
W0 = m.world({})
HEAD = {nm: gl2bl(W0[i][:3, 3]) for i, nm in enumerate(names)}
PAR = {nm: (names[m.parent[i]] if m.parent[i] >= 0 else None) for i, nm in enumerate(names)}
JN = [names[j] for j in m.joints]
prims = [p for p in m.primitives if p['skinned']]
X0 = gl2bl(np.vstack([p['positions'] for p in prims]))
JI = np.vstack([p['joints'] for p in prims])
WT = np.vstack([p['weights'] for p in prims])
TT, off = [], 0
for p in prims:
    TT.append(p['triangles'] + off)
    off += len(p['positions'])
TT = np.vstack(TT)
D = np.load(N / 'work' / 'rider_pose_v1.npz', allow_pickle=True)
idx = cKDTree(D['co']).query(X0)[1]
piece, group = D['piece'][idx], D['group'][idx]
SOL = json.load(open(N / 'work' / 'rider_solve_v1.json'))
DL = {} if opts.get('rest') else {k: np.array(v) for k, v in SOL['deltas'].items()}
DC = {}


def dcum(nm):
    if nm is None or not (nm.startswith('B_') or nm == 'Sword'):
        return np.eye(3)
    if nm not in DC:
        DC[nm] = dcum(PAR[nm]) @ DL.get(nm, np.eye(3))
    return DC[nm]


PH = {}


def phead(nm):
    if nm not in PH:
        p = PAR[nm]
        PH[nm] = HEAD[nm].copy() if p is None or not (p.startswith('B_') or p == 'Sword') else \
            phead(p) + dcum(p) @ (HEAD[nm] - HEAD[p])
    return PH[nm]


Rj = np.array([dcum(nm) if nm.startswith('B_') else np.eye(3) for nm in JN])
Pj = np.array([phead(nm) if nm.startswith('B_') else HEAD[nm] for nm in JN])
Hj = np.array([HEAD[nm] for nm in JN])
X = np.zeros_like(X0)
for k in range(JI.shape[1]):
    j = JI[:, k]
    X += WT[:, k, None] * (np.einsum('vij,vj->vi', Rj[j], X0 - Hj[j]) + Pj[j])
SV, MSW = D['sword_v'], D['sword_rest']
ST = D['sword_t']
SW_R = dcum('Sword')
S_rest = (np.c_[SV, np.ones(len(SV))] @ MSW.T)[:, :3]
S = (S_rest - HEAD['Sword']) @ SW_R.T + phead('Sword')
# ------------------------------------------------------------------ quick contacts
rider = group == 3
dom = np.array(JN)[JI[np.arange(len(JI)), WT.argmax(1)]]


def tris(mask):
    return TT[mask[TT].all(1)]


ARMB = [f'B_{s}_{b}' for s in 'LR' for b in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]
armish = np.isin(dom, ARMB) | np.char.startswith(dom.astype(str), 'B_L_Finger') | \
    np.char.startswith(dom.astype(str), 'B_R_Finger')
T_trunk = tris(rider & (piece == 4) & ~armish)
T_legs = tris(rider & (piece == 0))
T_helmet = tris(rider & np.isin(piece, [15, 33]))
T_bar = tris((group == 2) & (piece == 2))
low = {s: rider & np.isin(dom, [f'B_{s}_Forearm', f'B_{s}_Hand']) for s in 'LR'}
fing = {s: rider & np.char.startswith(dom.astype(str), f'B_{s}_Finger') for s in 'LR'}
blade = SV[:, 1] > 0.33
rep = {}


def inside(P, T, thr=0.5):
    w = np.abs(G.winding(P, X, T))
    k = w > thr
    dep = float(G.point_tri_distance(P[k], X, T).max()) if k.any() else 0.0
    return [int(k.sum()), round(dep * 100, 2)] + ([np.round(P[k].mean(0), 3).tolist()] if k.any() else [])


for s in 'LR':
    sel = low[s] | fing[s]
    for nm_, T in (('trunk', T_trunk), ('legs', T_legs), ('helmet', T_helmet)):
        rep[f'{s}_forearm_hand_in_{nm_}'] = inside(X[sel], T)
for nm_, T in (('trunk', T_trunk), ('legs', T_legs), ('helmet', T_helmet)):
    rep[f'blade_in_{nm_}'] = inside(S[blade], T)
rep['hilt_in_legs'] = inside(S[~blade], T_legs)
rep['L_fingers_in_bar'] = inside(X[fing['L']], T_bar)
rep['L_palm_in_bar'] = inside(X[rider & (dom == 'B_L_Hand')], T_bar)
dl = G.point_tri_distance(X[fing['L'] | (rider & (dom == 'B_L_Hand'))], X, T_bar)
rep['L_hand_within_1cm_of_bar'] = int((dl < 0.01).sum())
print('CONTACTS [verts inside, depth cm]', json.dumps(rep))
# ------------------------------------------------------------------ drawing
COL = {0: (120, 120, 125), 1: (150, 140, 120), 2: (140, 100, 70)}


def colour_of():
    c = np.array([COL.get(int(gr), (128, 128, 128)) for gr in group], float)
    skin = rider & np.isin(piece, [4])
    c[skin] = (120, 165, 120)
    c[rider & (piece == 0)] = (150, 120, 80)
    c[rider & ~np.isin(piece, [0, 4])] = (190, 170, 90)
    c[(group == 2) & (piece == 2)] = (200, 90, 80)
    FC = {'0': (255, 140, 25), '1': (65, 115, 255), '2': (50, 215, 240), '3': (240, 230, 50), '4': (230, 75, 230)}
    for s in 'LR':
        for i in np.where(fing[s])[0]:
            c[i] = FC[dom[i][len(f'B_{s}_Finger')]]
    return c


VC = colour_of()


def view_dir(v):
    if ',' in v:
        az, el = [math.radians(float(x)) for x in v.split(',')]
    else:
        az, el = {'front': (0, 0), 'right': (-90, 0), 'left': (90, 0), 'back': (180, 0), 'top': (0, 89.9),
                  'tq': (-40, 15)}[v]
        az, el = math.radians(az), math.radians(el)
    # camera looks along -d; d from the target toward the camera; az 0 = camera at -Y (front)
    d = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.99 else np.array([0, 1.0, 0])
    r = np.cross(up, d)
    r /= np.linalg.norm(r)
    return d, r, np.cross(d, r)


def hand_view(v):
    """'hR_front' etc.: views in the posed hand frame (front = the curled fingers, back, palm, radial), cropped."""
    s, kind = v[1], v.split('_', 1)[1]
    wr = phead(f'B_{s}_Hand')
    kn = np.mean([phead(f'B_{s}_Finger{i}') for i in range(1, 5)], 0)
    h = (kn - wr) / np.linalg.norm(kn - wr)
    a = phead(f'B_{s}_Finger1') - phead(f'B_{s}_Finger4')
    a = a - h * (a @ h)
    a /= np.linalg.norm(a)
    n = (1 if s == 'R' else -1) * np.cross(a, h)
    d, up = {'front': (h, a), 'back': (-n, a), 'palm': (n, a), 'radial': (a, h), 'ulnar': (-a, h)}[kind]
    r = np.cross(up, d)
    r /= np.linalg.norm(r)
    return d, r, np.cross(d, r), kn + n * 0.03


def raster(V, T, C, d, r, u, px):
    """Z-buffered flat-shaded triangles; V world points, T triangles, C per-triangle colour (0-255)."""
    x, y, z = V @ r, V @ u, V @ d
    lo, hi = np.array([x.min(), y.min()]), np.array([x.max(), y.max()])
    sc = (px - 20) / max(hi - lo)
    X2 = np.c_[(x - lo[0]) * sc + 10, px - 10 - (y - lo[1]) * sc]
    nrm = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    col = np.clip(C * (0.3 + 0.7 * np.abs(nrm @ d))[:, None], 0, 255)
    img = np.full((px, px, 3), 60.0)
    zb = np.full((px, px), -np.inf)
    for t in range(len(T)):
        a_, b_, c_ = X2[T[t]]
        x0, x1 = int(max(min(a_[0], b_[0], c_[0]), 0)), int(min(max(a_[0], b_[0], c_[0]), px - 1)) + 1
        y0, y1 = int(max(min(a_[1], b_[1], c_[1]), 0)), int(min(max(a_[1], b_[1], c_[1]), px - 1)) + 1
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        den = (b_[1] - c_[1]) * (a_[0] - c_[0]) + (c_[0] - b_[0]) * (a_[1] - c_[1])
        if abs(den) < 1e-12:
            continue
        w0 = ((b_[1] - c_[1]) * (gx - c_[0]) + (c_[0] - b_[0]) * (gy - c_[1])) / den
        w1 = ((c_[1] - a_[1]) * (gx - c_[0]) + (a_[0] - c_[0]) * (gy - c_[1])) / den
        w2 = 1 - w0 - w1
        k = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not k.any():
            continue
        zz = w0 * z[T[t, 0]] + w1 * z[T[t, 1]] + w2 * z[T[t, 2]]
        sub = zb[y0:y1, x0:x1]
        upd = k & (zz > sub)
        sub[upd] = zz[upd]
        img[y0:y1, x0:x1][upd] = col[t]
    return img.astype(np.uint8), sc


box = [float(x) for x in opts['box'].split(',')] if 'box' in opts else None
VV = np.vstack([X, S])
TA = np.vstack([TT, ST + len(X)])
CA = np.vstack([VC[TT[:, 0]], np.full((len(ST), 3), 235.0)])
is_sw = np.r_[np.zeros(len(TT), bool), np.ones(len(ST), bool)]
cen = VV[TA].mean(1)
for v in views:
    keep = np.ones(len(TA), bool)
    if box:
        keep = (cen[:, 0] >= box[0]) & (cen[:, 0] <= box[1]) & (cen[:, 1] >= box[2]) & (cen[:, 1] <= box[3]) & \
            (cen[:, 2] >= box[4]) & (cen[:, 2] <= box[5])
    if v.startswith('h') and '_' in v:
        d, r, u, ctr = hand_view(v)
        keep &= np.linalg.norm(cen - ctr, axis=1) < float(opts.get('crop', 0.2))
        if v.endswith('radial') or v.endswith('ulnar'):
            keep &= ~(is_sw & (np.abs((cen - ctr) @ d) > 0.1))
    else:
        d, r, u = view_dir(v)
    T_ = TA[keep]
    used = np.unique(T_)
    remap = np.full(len(VV), -1)
    remap[used] = np.arange(len(used))
    img, sc = raster(VV[used], remap[T_], CA[keep], d, r, u, PX)
    out = f'{prefix}_{v.replace(",", "_")}.png'
    Image.fromarray(img).save(out)
    print('VIEW', out, f'scale {sc:.0f} px/unit, {len(T_)} triangles')