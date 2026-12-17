"""Keep the gown panels above the floor where a clip drops the pelvis faster than the legs fold (Witch/Succubus v7,
2026-12-11: with panel_thigh.py the hem follows the pelvis 0.6 and the thighs 0.4; in Death's first 0.2 s she sits back,
the pelvis falling 19 cm while the thighs swing forward, and the hem went 13.9 cm under the floor; v5's calf weights
had held it at 6.3 cm).

Run after floor_fix.py (the root motion is final). Per --clips clip, at 48 fps: the lowest LOD0 vertex carrying Skirt
weight (skirt_settle.py's joint). Where it is under -FLOOR cm, the Skirt joint swings the panels forward about the
body's lateral axis through the pelvis (the axis turned with the pelvis), as cloth goes over thighs that swing up,
by the smallest angle (bisection, at most --max deg) that keeps it at -FLOOR. (A scale cannot do it: the joint's local
axes follow the pelvis bind, whose y is not up.) The per-frame angles take the maximum over +-2 frames and are eased
(3-frame mean, never below the angle needed), and are written as a rotation channel on Skirt over the whole clip.
Usage: skirt_floor.py <in glb> <out glb> [--clips Death] [--floor 0.5] [--max 80]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--clips', default='Death'); ap.add_argument('--floor', type=float, default=0.5)
ap.add_argument('--max', type=float, default=80.0)
a = ap.parse_args()
FLOOR = -a.floor / 100
g = Glb(Path(a.src)); doc = g.json; m = Model(g)
names = [n.get('name') or '' for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
K = ni['Skirt']; PEL = m.parent[K]; slot = m.joints.index(K)
pr = m.primitives[0]
sw = np.where(pr['joints'] == slot, pr['weights'], 0).sum(1)
sel = sw > 0.02
hp = np.c_[pr['positions'][sel], np.ones(int(sel.sum()))]; J = pr['joints'][sel]; Wt = pr['weights'][sel]
W0 = m.world({})
fwd = W0[ni['Bip01 R Toe0']][:3, 3] - W0[ni['Bip01 R Foot']][:3, 3]; fwd[1] = 0; fwd /= np.linalg.norm(fwd)
lat0 = np.cross([0.0, 1.0, 0.0], fwd)
Rp0 = W0[PEL][:3, :3] / np.linalg.norm(W0[PEL][:3, :3], axis=0)
lat_p = Rp0.T @ lat0                      # the lateral axis in the pelvis's own frame
print('SKIRTFLOOR panel vertices with Skirt weight', int(sel.sum()))


def unitq(q): return np.asarray(q, float) / np.linalg.norm(q)


def skirt_local(loc, ang):
    """Skirt's local TRS with a swing of ang rad about the pelvis-carried lateral axis."""
    t, q, s = loc.get(K, m.rest[K])
    Rl = quaternion_matrix(unitq(q))
    Q = Rotation.from_rotvec(lat_p * ang).as_matrix()   # in the pelvis frame: P_w @ Q @ Rl
    return [t, matrix_quaternion(Q @ Rl), s]


def lowest(local, ang):
    loc = dict(local); loc[K] = skirt_local(local, ang)
    W = m.world(loc); P = W[m.joints] @ m.inverse_binds
    return float(np.einsum('vk,vkij,vj->vi', Wt, P[J], hp)[:, 1].min())


for clip in a.clips.split(','):
    an = doc['animations'][m.clips[clip]]
    T = max(m.clip_times(clip)); ts = np.round(np.arange(0, T + 1e-6, 1 / 48), 6)
    locs = [m.sample(clip, float(t)) for t in ts]
    sign = 1.0
    worst = int(np.argmin([lowest(l, 0.0) for l in locs]))
    if lowest(locs[worst], np.radians(-20)) > lowest(locs[worst], np.radians(20)): sign = -1.0
    need = np.zeros(len(ts)); low0 = []
    for i, loc in enumerate(locs):
        y = lowest(loc, 0.0); low0.append(y)
        if y >= FLOOR: continue
        lo, hi = 0.0, np.radians(a.max)
        if lowest(loc, sign * hi) < FLOOR: need[i] = hi; continue
        for _ in range(18):
            mid = 0.5 * (lo + hi)
            if lowest(loc, sign * mid) >= FLOOR: hi = mid
            else: lo = mid
        need[i] = hi
    wide = np.array([need[max(0, i - 2):i + 3].max() for i in range(len(ts))])
    ang = np.maximum(np.array([wide[max(0, i - 1):i + 2].mean() for i in range(len(ts))]), need)
    low1 = [lowest(l, sign * x) for l, x in zip(locs, ang)]
    rot = np.array([skirt_local(l, sign * x)[1] for l, x in zip(locs, ang)])
    for k in range(1, len(rot)):
        if rot[k] @ rot[k - 1] < 0: rot[k] = -rot[k]
    an['samplers'].append({'input': g.append_accessor(ts[:, None].astype(np.float32), 'SCALAR'),
                           'output': g.append_accessor(rot.astype(np.float32), 'VEC4'), 'interpolation': 'LINEAR'})
    old = [ch for ch in an['channels'] if ch['target']['node'] == K and ch['target']['path'] == 'rotation']
    if old: old[0]['sampler'] = len(an['samplers']) - 1
    else: an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': K, 'path': 'rotation'}})
    hit = ang > 1e-4
    print(f'SKIRTFLOOR {clip}: lowest {min(low0)*100:.1f} -> {min(low1)*100:.1f} cm; swing max {np.degrees(ang.max()):.0f} deg '
          f'on {int(hit.sum())} of {len(ts)} frames' + (f' ({ts[hit][0]:.3f}-{ts[hit][-1]:.3f} s)' if hit.any() else ''))
g.write(Path(a.dst))
