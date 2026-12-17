"""EBORA's die2 throws the legs up as she lands on her back (one knee raised, the other leg lifted about 30 degrees):
under a floor-length gown that reads as the gown flung into the air. The leg joints (Thigh, Calf, Foot, Toe0) are eased
toward their rest rotation relative to the pelvis (legs straight and together under the gown) by a smooth weight over
normalised time u: 0 until u0, smoothstep to W by u1, held to the end, and held at W in Dead (its pose is Death's end).
Then, with the same weight, each thigh turns (in world space, about its hip) so the straight leg lies along the floor,
5 degrees down from horizontal: the torso rests on the spread wings, so straight legs relative to the tilted pelvis still
pointed up. The early sit-down (knees bending as she drops) stays as EBORA plays it. Death is EBORA's only standing death
(FallDown1, fall1, DieAir1 start in the air), so die2 stays the Death clip.
Args: <in glb> <out glb> [W 0.85] [u0 0.22] [u1 0.5]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, slerp, matrix_quaternion
a = sys.argv[1:]
IN, OUT = a[0], a[1]
WMAX = float(a[2]) if len(a) > 2 else 0.85; U0 = float(a[3]) if len(a) > 3 else 0.22; U1 = float(a[4]) if len(a) > 4 else 0.5
g = Glb(Path(IN)); doc = g.json
names = [n.get('name') or '' for n in doc['nodes']]
LEG = {i for i, n in enumerate(names) if any(f'Bip01 {s} {k}' == n for s in 'LR' for k in ('Thigh', 'Calf', 'Foot', 'Toe0'))}
dur = {an['name']: max(float(g.accessor(s['input']).max()) for s in an['samplers']) for an in doc['animations']}
done = []
for an in doc['animations']:
    if an['name'] not in ('Death', 'Dead'): continue
    for ch in an['channels']:
        node = ch['target']['node']
        if node not in LEG or ch['target']['path'] != 'rotation': continue
        smp = an['samplers'][ch['sampler']]
        t = g.accessor(smp['input'])[:, 0].astype(float); q = g.accessor(smp['output']).astype(float)
        rest = np.array(doc['nodes'][node].get('rotation', [0, 0, 0, 1]), float)
        if an['name'] == 'Death':
            u = t / dur['Death']; s = np.clip((u - U0) / (U1 - U0), 0, 1); w = WMAX * s * s * (3 - 2 * s)
        else:
            w = np.full(len(t), WMAX)
        out = np.array([slerp(qi, rest if np.dot(qi, rest) >= 0 else -rest, wi) for qi, wi in zip(q, w)])
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        smp['output'] = g.append_accessor(out.astype(np.float32), 'VEC4')
        done.append(f"{an['name']}:{names[node]}")
# pass 2: thighs along the floor
m = Model(g)
ix = {n: i for i, n in enumerate(names)}


def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b)
    if np.linalg.norm(v) < 1e-9: return np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))


def axis_angle(R, w):
    ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if ang < 1e-8: return np.eye(3)
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
    a = ang * w; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


DOWN = np.radians(5)
for an in doc['animations']:
    if an['name'] not in ('Death', 'Dead'): continue
    for S in 'LR':
        th, ft = ix[f'Bip01 {S} Thigh'], ix[f'Bip01 {S} Foot']
        ch = next(c for c in an['channels'] if c['target']['node'] == th and c['target']['path'] == 'rotation')
        smp = an['samplers'][ch['sampler']]; t = g.accessor(smp['input'])[:, 0].astype(float)
        if an['name'] == 'Death':
            u = t / dur['Death']; s_ = np.clip((u - U0) / (U1 - U0), 0, 1); w = s_ * s_ * (3 - 2 * s_)
        else:
            w = np.ones(len(t))
        out = []
        for ti, wi in zip(t, w):
            Wd = m.world(m.sample(an['name'], ti))
            d = Wd[ft][:3, 3] - Wd[th][:3, 3]; h = np.array([d[0], 0, d[2]])
            tgt = h / max(np.linalg.norm(h), 1e-9) * np.cos(DOWN) + np.array([0, -np.sin(DOWN), 0])
            R = axis_angle(rot_between(d, tgt), wi)
            Rt = Wd[th][:3, :3] / np.linalg.norm(Wd[th][:3, :3], axis=0); Rp = Wd[m.parent[th]][:3, :3]
            Rp = Rp / np.linalg.norm(Rp, axis=0)
            q = matrix_quaternion(Rp.T @ R @ Rt); out.append(q / np.linalg.norm(q))
        smp['output'] = g.append_accessor(np.array(out, np.float32), 'VEC4')
g.write(Path(OUT))
print('DEATHLEGS', len(done), 'channels, W', WMAX, 'u', U0, U1)
