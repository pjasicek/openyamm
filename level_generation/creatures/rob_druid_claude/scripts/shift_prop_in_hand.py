"""Move a keyed prop node (any parent: the base druid's Spear hangs under B_Pelvis and is keyed to follow the left
hand) by a constant offset in a hand's frame, at every key of every clip: S' = H T(d) H^-1 S, written back to the
node's own parent space. The offset fades out where the prop has left the hand (a dropped weapon in Death): full
weight while the hand joint is within NEAR of the prop's grip origin, none beyond FAR.
Usage: shift_prop_in_hand.py <in glb> <out glb> <prop node> <hand node> <dx> <dy> <dz>   (metres, hand-local)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb as wglb  # noqa: E402

import os  # noqa: E402
NEAR, FAR = float(os.environ.get("SHIFT_NEAR", 0.12)), float(os.environ.get("SHIFT_FAR", 0.25))
src, out, prop, hand = sys.argv[1:5]
d = np.array([float(v) for v in sys.argv[5:8]])
g = Glb(Path(src))
m = Model(g)
gw = wglb.Glb(src)
doc = gw.doc
names = [n.get('name') for n in doc['nodes']]
pi, hi = names.index(prop), names.index(hand)
parent = m.parent[pi]


def quat_of(R):
    w = np.sqrt(max(0.0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    x = np.sqrt(max(0.0, 1 + R[0, 0] - R[1, 1] - R[2, 2])) / 2
    y = np.sqrt(max(0.0, 1 - R[0, 0] + R[1, 1] - R[2, 2])) / 2
    z = np.sqrt(max(0.0, 1 - R[0, 0] - R[1, 1] + R[2, 2])) / 2
    x = np.copysign(x, R[2, 1] - R[1, 2])
    y = np.copysign(y, R[0, 2] - R[2, 0])
    z = np.copysign(z, R[1, 0] - R[0, 1])
    return np.array([x, y, z, w])


report = {}
for clip, ai in m.clips.items():
    a = doc['animations'][ai]
    ch = {c['target']['path']: c for c in a['channels'] if c['target']['node'] == pi}
    if 'translation' not in ch:
        continue
    st = a['samplers'][ch['translation']['sampler']]
    times = gw.accessor(st['input']).reshape(-1)
    T = gw.accessor(st['output']).astype(np.float64).reshape(-1, 3).copy()
    rot_ok = 'rotation' in ch
    if rot_ok:
        sr = a['samplers'][ch['rotation']['sampler']]
    ws = []
    for k, t in enumerate(times):
        w = m.world(m.sample(clip, float(t)))
        H, S, Pp = w[hi], w[pi], w[parent]
        dist = np.linalg.norm(H[:3, 3] - S[:3, 3])
        wt = float(np.clip((FAR - dist) / (FAR - NEAR), 0, 1))
        ws.append(wt)
        shift_world = H[:3, :3] @ (d * wt)          # pure translation in world (the hand's rotation of d)
        S2 = S.copy()
        S2[:3, 3] += shift_world
        L = np.linalg.inv(Pp) @ S2
        # keep the node's own rotation and scale keys: only its translation changes in the parent's space
        T[k] = L[:3, 3]
    gw.set_accessor(st['output'], T.astype(np.float32))
    report[clip] = (len(times), round(min(ws), 2), round(max(ws), 2))
n = doc['nodes'][pi]
w = m.world({})
H = w[hi]
Pp = w[parent]
S = w[pi].copy()
dist = np.linalg.norm(H[:3, 3] - S[:3, 3])
if dist < FAR:
    S[:3, 3] += H[:3, :3] @ d
    n['translation'] = (np.linalg.inv(Pp) @ S)[:3, 3].tolist()
gw.save(out)
print('SHIFTED', prop, 'in', hand, d.tolist(), report, '->', out)
