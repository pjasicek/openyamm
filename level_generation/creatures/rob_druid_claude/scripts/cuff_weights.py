"""The druid's left bracer cuff tore at the wrist in Attack (coordinator 2026-12-11): its painted cuff, which runs on
over the wrist, carried 30-95 % hand weight, so a strong wrist bend dragged its triangles into the palm. The cuff
vertices (bracer paint in tier A's base colour, yellow or its black pattern, within the wrist zone, filled across
the pattern's gaps by their neighbours) give their hand and finger weight to the forearm twist bone, on every mesh
(LOD0-3 and the shadow meshes; far LODs by the nearest LOD0 vertex). The skin beyond the cuff edge keeps its blend.
Usage: cuff_weights.py <in glb> <out glb> [--side L] [--zone -4,9] [--report]   (zone: cm from the hand joint)"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--side', default='L')
ap.add_argument('--zone', default='-4,9')
ap.add_argument('--report', action='store_true')
ap.add_argument('--margin', type=float, default=0.006, help='m past the cuff edge still fully on the forearm')
ap.add_argument('--smooth', type=int, default=3, help='ramp smoothing passes over the mesh')
ap.add_argument('--twist-base', type=float, default=0.43, help='forearm twist share along the forearm')
ap.add_argument('--twist-lo', type=float, default=0.75, help='elbow-wrist fraction: start of the evened zone')
ap.add_argument('--twist-hi', type=float, default=1.3, help='elbow-wrist fraction: end of the evened zone')
ap.add_argument('--twist-from', type=float, default=9.0, help='elbow-wrist fraction where the share starts rising')
ap.add_argument('--twist-to', type=float, default=10.0, help='elbow-wrist fraction where the share reaches 1')
ap.add_argument('--ramp', type=float, default=0.02, help='m past the cuff edge over which the hand weight comes back')
a = ap.parse_args()
SD = f'B_{a.side}_'
z0, z1 = (float(v) / 100 for v in a.zone.split(','))

g = Glb(a.src)
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
skin = doc['skins'][0]
joints = skin['joints']
jn = [names[j] for j in joints]
IB = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
jp = {jn[k]: np.linalg.inv(IB[k])[:3, 3] for k in range(len(jn))}
wr = jp[SD + 'Hand']
kn = np.mean([jp[f'{SD}Finger{f}'] for f in (1, 2, 3, 4)], 0)
fd = (kn - wr) / np.linalg.norm(kn - wr)
hand_ids = [k for k, n in enumerate(jn) if n == SD + 'Hand' or n.startswith(SD + 'Finger')]
to = jn.index(SD + 'ForearmTwist') if SD + 'ForearmTwist' in jn else jn.index(SD + 'Forearm')
fa = jn.index(SD + 'Forearm')

body = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
pr0 = doc['meshes'][body]['primitives'][0]
P0 = g.accessor(pr0['attributes']['POSITION'])
UV = g.accessor(pr0['attributes']['TEXCOORD_0'])
T0 = g.accessor(pr0['indices']).reshape(-1, 3)
mat = doc['materials'][pr0['material']]
img = g.image(doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
img = np.asarray(img.convert('RGB'), float) / 255
H, Wd = img.shape[:2]
px = img[np.clip((UV[:, 1] % 1) * H, 0, H - 1).astype(int), np.clip((UV[:, 0] % 1) * Wd, 0, Wd - 1).astype(int)]
mx, mn = px.max(1), px.min(1)
sat = (mx - mn) / np.maximum(mx, 1e-6)
r, gg, b = px.T
hue = np.degrees(np.arctan2(np.sqrt(3) * (gg - b), 2 * r - gg - b)) % 360
x = (P0 - wr) @ fd
zone = (x >= z0) & (x <= z1) & (np.linalg.norm(P0 - wr - np.outer(x, fd), axis=1) < 0.08)
yellow = (hue >= 35) & (hue <= 70) & (sat > 0.35) & (mx > 0.3)
dark = mx < 0.22
cuff = zone & (yellow | dark)
# fill: a zone vertex most of whose neighbours are cuff is cuff (the pattern's thin gaps); two passes
nb = [set() for _ in range(len(P0))]
for t in T0:
    for i in range(3):
        nb[t[i]].update((t[(i + 1) % 3], t[(i + 2) % 3]))
for _ in range(2):
    new = cuff.copy()
    for v in np.flatnonzero(zone & ~cuff):
        ns = list(nb[v])
        if ns and np.mean(cuff[ns]) >= 0.6:
            new[v] = True
    cuff = new
tz = zone[T0].all(1) & (cuff[T0].sum(1) >= 2)    # a triangle mostly on the cuff is the cuff's edge: all of it
cuff[T0[tz].reshape(-1)] = True
J0 = g.accessor(pr0['attributes']['JOINTS_0']).astype(int)
W0 = g.accessor(pr0['attributes']['WEIGHTS_0']).astype(float)
wh = (W0 * np.isin(J0, hand_ids)).sum(1)
print(f'cuff vertices {int(cuff.sum())} in the zone ({int(zone.sum())}); with hand weight {int((cuff & (wh > 0)).sum())};'
      f' x {x[cuff].min()*100:.1f}..{x[cuff].max()*100:.1f} cm')
if a.report:
    for lo in range(int(z0 * 100), int(z1 * 100)):
        s = zone & (x * 100 >= lo) & (x * 100 < lo + 1)
        if s.any():
            print(f'  {lo:+3d} cm: zone {int(s.sum()):3d}  cuff {int((s & cuff).sum()):3d}  hand w of cuff '
                  f'{wh[s & cuff].max() if (s & cuff).any() else 0:.2f}  skin-coloured with hand w {int((s & ~cuff & (wh > 0)).sum())}')
    raise SystemExit(0)
# the skin past the cuff keeps at most (surface distance from the cuff) / ramp of its hand weight, the rest goes to the
# forearm twist: the bend starts past the cuff instead of 3-5 cm inside it (the hand joint sits that deep)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
key_ = np.round(P0 / 1e-5).astype(np.int64)
_, weld = np.unique(key_, axis=0, return_inverse=True)
weld = weld.reshape(-1)
nw = weld.max() + 1
ea = np.r_[T0[:, 0], T0[:, 1], T0[:, 2]]
eb = np.r_[T0[:, 1], T0[:, 2], T0[:, 0]]
el = np.linalg.norm(P0[ea] - P0[eb], axis=1) + 1e-9
G_ = coo_matrix((el, (weld[ea], weld[eb])), shape=(nw, nw)).tocsr()
src = np.unique(weld[cuff])
dist = dijkstra(G_, directed=False, indices=src, min_only=True, limit=a.ramp * 2)
dist = dist[weld]
keep = np.clip((dist - a.margin) / a.ramp, 0, 1)
keep[~np.isfinite(keep)] = 1.0
keep[cuff] = 0.0
keep_frac = np.where(wh > 0, np.minimum(1.0, keep / np.maximum(wh, 1e-9)), 1.0)
tree = cKDTree(P0)
moved = {}
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        at = pr['attributes']
        if 'JOINTS_0' not in at:
            continue
        P = g.accessor(at['POSITION'])
        if pr is pr0:
            kf = keep_frac
        else:
            dd_, near = tree.query(P)
            kf = np.where(dd_ < 0.01, keep_frac[near], 1.0)
        sel = kf < 0.999
        for js, ws in (('JOINTS_0', 'WEIGHTS_0'), ('JOINTS_1', 'WEIGHTS_1')):
            if js not in at:
                continue
        J = g.accessor(at['JOINTS_0']).astype(int)
        Wt = g.accessor(at['WEIGHTS_0']).astype(float)
        extra = 'JOINTS_1' in at
        if extra:
            J1 = g.accessor(at['JOINTS_1']).astype(int)
            W1 = g.accessor(at['WEIGHTS_1']).astype(float)
            J, Wt = np.c_[J, J1], np.c_[Wt, W1]
        cnt = 0
        for v in np.flatnonzero(sel):
            hk = np.isin(J[v], hand_ids) & (Wt[v] > 0)
            if not hk.any():
                continue
            w = Wt[v, hk].sum() * (1 - kf[v])
            Wt[v, hk] *= kf[v]
            # to the forearm and its twist bone in the vertex's own split (the cuff's 0.55 / 0.45 when it has none),
            # so it shears with its neighbours when the forearm twists
            fw = {j_: float(Wt[v, J[v] == j_].sum()) for j_ in (fa, to)}
            tot = fw[fa] + fw[to]
            share = {fa: fw[fa] / tot, to: fw[to] / tot} if tot > 0.05 else {fa: 0.55, to: 0.45}
            for j_ in (fa, to):
                slot = np.flatnonzero(J[v] == j_)
                if len(slot):
                    Wt[v, slot[0]] += w * share[j_]
                else:
                    free = np.flatnonzero((Wt[v] <= 1e-6) | (hk & (Wt[v] <= 1e-6)))
                    if not len(free):
                        free = [int(np.argmin(Wt[v]))]
                    J[v, free[0]] = j_
                    Wt[v, free[0]] += w * share[j_]
            cnt += 1
        if not cnt:
            continue
        Wt /= Wt.sum(1, keepdims=True)
        jt = doc['accessors'][at['JOINTS_0']]['componentType']
        g.set_accessor(at['JOINTS_0'], J[:, :4].astype({5121: np.uint8, 5123: np.uint16}[jt]))
        g.set_accessor(at['WEIGHTS_0'], Wt[:, :4].astype(np.float32) if doc['accessors'][at['WEIGHTS_0']]['componentType'] == 5126
                       else np.round(Wt[:, :4] * 255).astype(np.uint8))
        if extra:
            g.set_accessor(at['JOINTS_1'], J[:, 4:].astype({5121: np.uint8, 5123: np.uint16}[jt]))
            g.set_accessor(at['WEIGHTS_1'], Wt[:, 4:].astype(np.float32))
        moved[mesh['name']] = moved.get(mesh['name'], 0) + cnt
# the twist share near the wrist: the base gives the cuff's end vertices 100 % twist beside 43 % ones, and the
# twist bone rolls 70 deg in Standing and 100 deg in Attack, so those rows roll 30-58 deg apart and tear; the
# cuff's end now shares the sleeve's 0.43 (a rise toward the wrist, --twist-from/--twist-to, rolls the whole cuff)
el_ = jp[SD + 'Forearm']
Lf_ = np.linalg.norm(wr - el_)
ax_ = (wr - el_) / Lf_


def share_at(Pq):
    sq = (Pq - el_) @ ax_ / Lf_
    u_ = np.clip((sq - a.twist_from) / (a.twist_to - a.twist_from), 0, 1)
    return a.twist_base + (1 - a.twist_base) * u_ * u_ * (3 - 2 * u_), (sq > a.twist_lo) & (sq < a.twist_hi)


twisted = {}
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        at = pr['attributes']
        if 'JOINTS_0' not in at:
            continue
        P = g.accessor(at['POSITION'])
        J = g.accessor(at['JOINTS_0']).astype(int)
        Wt = g.accessor(at['WEIGHTS_0']).astype(float)
        extra = 'JOINTS_1' in at
        if extra:
            J, Wt = np.c_[J, g.accessor(at['JOINTS_1']).astype(int)], np.c_[Wt, g.accessor(at['WEIGHTS_1']).astype(float)]
        sh, inr = share_at(P)
        rad_ = np.linalg.norm(P - el_ - np.outer((P - el_) @ ax_, ax_), axis=1)
        cnt = 0
        for v in np.flatnonzero(inr & (rad_ < 0.09)):
            F = float(Wt[v, J[v] == fa].sum() + Wt[v, J[v] == to].sum())
            if F < 0.05:
                continue
            Wt[v, (J[v] == fa) | (J[v] == to)] = 0
            for j_, w_ in ((to, F * sh[v]), (fa, F * (1 - sh[v]))):
                slot = np.flatnonzero(J[v] == j_)
                if not len(slot):
                    slot = np.flatnonzero(Wt[v] <= 1e-6)
                    if not len(slot):
                        slot = [int(np.argmin(Wt[v]))]
                    J[v, slot[0]] = j_
                Wt[v, slot[0]] += w_
            cnt += 1
        if not cnt:
            continue
        Wt /= Wt.sum(1, keepdims=True)
        jt = doc['accessors'][at['JOINTS_0']]['componentType']
        g.set_accessor(at['JOINTS_0'], J[:, :4].astype({5121: np.uint8, 5123: np.uint16}[jt]))
        g.set_accessor(at['WEIGHTS_0'], Wt[:, :4].astype(np.float32))
        if extra:
            g.set_accessor(at['JOINTS_1'], J[:, 4:].astype({5121: np.uint8, 5123: np.uint16}[jt]))
            g.set_accessor(at['WEIGHTS_1'], Wt[:, 4:].astype(np.float32))
        twisted[mesh['name']] = cnt
print('TWIST share smoothed', twisted)
g.save(a.out)
print('CUFF weights to', jn[fa], '+', jn[to], moved, '->', a.out)
