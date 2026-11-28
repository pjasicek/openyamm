"""Hellwyrm extra clips on the MM9 Dragon King skeleton (30 fps, from the accepted MM9 clips of work/dk_runtime.glb):

- Bite (1.0 s, impact 0.45 s): MM9 rAttack1's head thrust with the neck/head deviation from the stand pose x1.6
  (quaternion power, axis-free), the jaw open with it until 0.38 s and snapping shut by 0.45 s, held shut after.
- TakeOff (1.8 s): MM9 land's last 1.8 s (ground to 6.4 units up) played backwards; the circling XZ drift of the
  centre is removed (the flight starts straight up from the spot).
Writes work/extra_clips.json ({clip: {"node|path": [times, values]}}) for build_lod0.py."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbanim as g

P = Path(__file__).resolve().parents[1]
j, b = g.read(P / 'work/dk_runtime.glb')
idx = {n.get('name'): i for i, n in enumerate(j['nodes'])}
FPS = 30
out = {}

# Bite
ar = g.clip(j, b, 'AttackRanged')
st = g.clip(j, b, 'Standing')
T = np.arange(0, 1.0 + 1e-6, 1 / FPS)
NECK = {idx[n] for n in ('Xneckpiv', 'XneckA', 'XneckB', 'Bip01 Head', 'XneckD', 'Xheadpiv', 'Xhead')}
JAW = {idx[n] for n in ('Xjawbase', 'Xjawpivot', 'Xjaw')}


def qpow(q, k):
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    q = np.where(q[:, 3:4] < 0, -q, q)
    ang = 2 * np.arccos(np.clip(q[:, 3], -1, 1))
    ax = q[:, :3] / np.maximum(np.linalg.norm(q[:, :3], axis=1, keepdims=True), 1e-9)
    return g.qaxis_vec(ax, ang * k) if hasattr(g, 'qaxis_vec') else np.concatenate(
        [ax * np.sin(ang * k / 2)[:, None], np.cos(ang * k / 2)[:, None]], 1)


def qinv(q):
    return q * np.array([-1, -1, -1, 1])


bite = {}
for (node, path), (t, v) in ar.items():
    if path == 'rotation':
        q = g.slerp_sample(t, v, T)
        if node in NECK and (node, path) in st:
            q0 = g.slerp_sample(*st[(node, path)], np.zeros(1))[0]
            d = g.qmul(q, qinv(np.broadcast_to(q0, q.shape)))
            q = g.qmul(qpow(d, 1.6), np.broadcast_to(q0, q.shape))
        if node in JAW:
            closed = g.slerp_sample(t, v, np.zeros(1))[0]
            tt = np.where(T < 0.38, T, 0.38)
            q = g.slerp_sample(t, v, tt)
            f = np.clip((T - 0.38) / 0.07, 0, 1)[:, None]
            c = np.broadcast_to(closed, q.shape).copy()
            c[(c * q).sum(1) < 0] *= -1
            q = q * (1 - f) + c * f
            q /= np.linalg.norm(q, axis=1, keepdims=True)
        bite[f'{node}|{path}'] = [T.tolist(), q.tolist()]
    else:
        bite[f'{node}|{path}'] = [T.tolist(), g.lerp_sample(t, v, T).tolist()]
out['Bite'] = bite

# TakeOff
land = g.clip(j, b, 'Land')
end = max(float(t[-1]) for t, _ in land.values())
T2 = np.arange(0, 1.8 + 1e-6, 1 / FPS)
src = end - T2
take = {}
for (node, path), (t, v) in land.items():
    if path == 'rotation':
        val = g.slerp_sample(t, v, src)
    else:
        val = g.lerp_sample(t, v, src)
        if node == idx['Xcenter'] and path == 'translation':
            ground = g.lerp_sample(t, v, np.array([end]))[0]
            val[:, 0] = ground[0]
            val[:, 2] = ground[2]
    take[f'{node}|{path}'] = [T2.tolist(), val.tolist()]
out['TakeOff'] = take
(P / 'work/extra_clips.json').write_text(json.dumps(out))
jaw = ar[(idx['Xjaw'], 'rotation')] if (idx['Xjaw'], 'rotation') in ar else None
print('clips', list(out), 'channels', len(bite), len(take), 'jaw channel', jaw is not None)
