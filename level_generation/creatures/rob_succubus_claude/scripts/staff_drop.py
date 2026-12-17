"""The staff falls flat in Death and lies on the floor in Dead (the witch's wand could stand up from the corpse's fist;
an 0.85 m staff stood 39 deg off upright over the corpse and its butt went 4 cm into the floor). The Staff joint (a
child of the fist, at the fist centre) turns about the fist in the hand's frame: at the Dead pose the rotation that
pitches the staff's axis about the horizontal line across it until the orb's centre (ORB m out along the axis) sits
RADIUS above the floor; Death eases into it (smoothstep over U0..U1 of the clip), Dead holds it. The hand keeps its
fist; only the staff turns in it, as if it slipped while she fell.
Usage: staff_drop.py <in glb> <out glb> [U0 U1]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion, slerp

src, dst = sys.argv[1], sys.argv[2]
U0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45
U1 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.85
ORB, RADIUS = 0.61, 0.058
g = Glb(Path(src)); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
staff = ni['Staff']; hand = m.parent[staff]
jn = [names[j] for j in m.joints]
P = [p for p in m.primitives if p['skinned']]
X = np.concatenate([p['positions'] for p in P])
dom = np.concatenate([np.array([jn[p['joints'][i][np.argmax(p['weights'][i])]] for i in range(len(p['positions']))]) for p in P])
sv = X[dom == 'Staff']
Bs = np.linalg.inv(m.inverse_binds[m.joints.index(staff)])
ax = np.linalg.svd(sv - sv.mean(0))[2][0]
pr = (sv - Bs[:3, 3]) @ ax
if abs(pr.min()) > abs(pr.max()): ax = -ax
Rs = Bs[:3, :3] / np.linalg.norm(Bs[:3, :3], axis=0)
ax_local = Rs.T @ ax                      # the staff's axis in the Staff joint's frame


def unit(M):
    return M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)


Wd = m.world(m.sample('Dead', 0.0))
a = unit(Wd[staff]) @ ax_local; a /= np.linalg.norm(a)
o = Wd[staff][:3, 3]
up = np.array([0.0, 1.0, 0.0])
# target: the orb's centre at RADIUS above the floor, the axis keeping its heading
h = np.array([a[0], 0.0, a[2]]); h /= np.linalg.norm(h)
s = np.clip((RADIUS - o[1]) / ORB, -0.9, 0.9)          # sin of the elevation
t = h * np.sqrt(1 - s * s) + up * s
k = np.cross(a, t); sn = np.linalg.norm(k); cs = a @ t
K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]) / max(sn, 1e-9)
ang = np.arctan2(sn, cs)
R = np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K
Rh = unit(Wd[hand])
Rloc = Rh.T @ R @ Rh                      # the same turn in the hand's frame
q_turn = matrix_quaternion(Rloc); q_turn /= np.linalg.norm(q_turn)
print('DROP fist y %.3f, axis %.0f deg from up -> %.0f, turn %.0f deg' % (
    o[1], np.degrees(np.arccos(np.clip(a @ up, -1, 1))), np.degrees(np.arccos(np.clip(t @ up, -1, 1))), np.degrees(ang)))
rest_q = np.array(doc['nodes'][staff].get('rotation', [0, 0, 0, 1.0]))
for clip in ('Death', 'Dead'):
    anim = doc['animations'][m.clips[clip]]
    T = max(float(g.accessor(sm['input']).max()) for sm in anim['samplers'])
    times = np.linspace(0, T, max(2, int(round(T * 30)) + 1))
    old = next((c for c in anim['channels'] if c['target']['node'] == staff and c['target']['path'] == 'rotation'), None)
    out = []
    for tm in times:
        q = m.sample(clip, float(tm)).get(staff, [None, rest_q])[1] if old else rest_q
        if clip == 'Death':
            u = np.clip((tm / T - U0) / (U1 - U0), 0, 1); w = u * u * (3 - 2 * u)
        else:
            w = 1.0
        qt = slerp(np.array([0, 0, 0, 1.0]), q_turn, w)
        M = quaternion_matrix(qt) @ quaternion_matrix(q / np.linalg.norm(q))
        qn = matrix_quaternion(M); qn /= np.linalg.norm(qn)
        out.append(qn)
    out = np.array(out)
    for i in range(1, len(out)):
        if out[i] @ out[i - 1] < 0: out[i] = -out[i]
    anim['samplers'].append({'input': g.append_accessor(times[:, None].astype(np.float32), 'SCALAR'),
                             'output': g.append_accessor(out.astype(np.float32), 'VEC4'), 'interpolation': 'LINEAR'})
    if old is not None:
        old['sampler'] = len(anim['samplers']) - 1
    else:
        anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': staff, 'path': 'rotation'}})
    print('DROP', clip, 'keys', len(times))
g.write(Path(dst))
print('WROTE', dst)
