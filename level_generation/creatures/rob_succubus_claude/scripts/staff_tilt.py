"""Tilt the staff down in the idle and travel clips (Maestro xm1222 stands with the staff slanting down and forward, the
orb near her knees; EBORA's idle wrist holds the fist's axis level, so the 0.85 m staff stuck straight forward like a
lance): every rotation key of the staff hand (Bip01 L Hand, her right in MM9's raw space) in the listed clips is turned
in world space about the wrist so the staff's axis pitches DEG further down (in the vertical plane through the axis;
the rotation is about the horizontal line across the axis, so the staff keeps its heading). A constant angle per clip,
so no new motion; the clips' own sway stays. The clips that raise the staff (attacks, Hit, Death) are left alone.
Usage: staff_tilt.py <in glb> <out glb> [DEG] [clips comma list]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion

src, dst = sys.argv[1], sys.argv[2]
DEG = float(sys.argv[3]) if len(sys.argv) > 3 else 35.0
CLIPS = sys.argv[4].split(',') if len(sys.argv) > 4 else ['Standing', 'Walking', 'Running', 'Fidget']
g = Glb(Path(src)); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
hand, staff = ni['Bip01 L Hand'], ni['Staff']
par = m.parent[hand]
# the staff's axis in the Staff joint's frame: from its vertices at rest (butt -> far end)
rest_world = m.world({})
P = [p for p in m.primitives if p['skinned']]
jn = [names[j] for j in m.joints]
X = np.concatenate([p['positions'] for p in P])
dom = np.concatenate([np.array([jn[p['joints'][i][np.argmax(p['weights'][i])]] for i in range(len(p['positions']))]) for p in P])
sv = X[dom == 'Staff']
if not len(sv): raise SystemExit('no Staff vertices')
c = sv.mean(0); ax = np.linalg.svd(sv - c)[2][0]
# bind (rest) world matrix of the Staff joint (at the fist centre) -> the far (orb) end and the local axis
Bs = np.linalg.inv(m.inverse_binds[m.joints.index(staff)])
pr = (sv - Bs[:3, 3]) @ ax
if abs(pr.min()) > abs(pr.max()): ax = -ax
Rs = Bs[:3, :3] / np.linalg.norm(Bs[:3, :3], axis=0)
ax_local = Rs.T @ ax
rad = np.radians(DEG)
for clip in CLIPS:
    if clip not in m.clips: continue
    anim = doc['animations'][m.clips[clip]]
    ch = next((c for c in anim['channels'] if c['target']['node'] == hand and c['target']['path'] == 'rotation'), None)
    if ch is None: print('TILT', clip, 'no hand rotation channel'); continue
    smp = anim['samplers'][ch['sampler']]
    times = g.accessor(smp['input'])[:, 0]; rots = g.accessor(smp['output']).astype(np.float64).copy()
    out = []
    for t, q in zip(times, rots):
        Wd = m.world(m.sample(clip, float(t)))
        Rp = Wd[par][:3, :3] / np.linalg.norm(Wd[par][:3, :3], axis=0)
        Rst = Wd[staff][:3, :3] / np.linalg.norm(Wd[staff][:3, :3], axis=0)
        a = Rst @ ax_local; a /= np.linalg.norm(a)
        up = np.array([0.0, 1.0, 0.0])
        k = np.cross(a, up)                          # horizontal, across the axis: pitching about it moves a down
        if np.linalg.norm(k) < 1e-6: out.append(q); continue
        k /= np.linalg.norm(k)
        K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        R = np.eye(3) + np.sin(-rad) * K + (1 - np.cos(-rad)) * K @ K    # minus: away from up
        Rh = Rp @ quaternion_matrix(q / np.linalg.norm(q))[:3, :3]
        qn = matrix_quaternion(Rp.T @ R @ Rh); qn /= np.linalg.norm(qn)
        if qn @ q < 0: qn = -qn
        out.append(qn)
    smp['output'] = g.append_accessor(np.array(out, np.float32), 'VEC4')
    print('TILT', clip, 'keys', len(times), 'deg', DEG)
g.write(Path(dst))
print('WROTE', dst)
