"""Spell-effect sockets for the Succubus (copy of the Witch's; the wand socket became the staff orb's) (coordinator 2026-12-11): non-deforming joints (no vertex weights), as on the
monk (Socket_Palm_Left/Right joints under the hands) and the magog (4.5 cm off the palm, local +Y out of the palm):
- Socket_Palm_Left under Bip01 R Hand (her open left hand, MM9 raw L/R): palm centre (wrist + 6.5 cm along the hand
  towards the middle finger root) + 3 cm along the palm normal; the normal is the side the fingers curl to (finger
  1-4 tip centroids against their root centroids, across the hand axis), at the bind pose;
- Socket_Palm_Right under Bip01 L Hand (the wand fist): the same frame, 2 cm beyond the curled fingers;
- Socket_Staff_Orb under Staff: the orb's centre (9 cm back from the staff's far extreme along its long axis, the end
  away from the fist; add_staff.py PROFILE: orb widest at 0.61, tip 0.70), local +Y along the staff.
Usage: palm_sockets.py <in glb> <out glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion

src, dst = sys.argv[1], sys.argv[2]
g = Glb(Path(src)); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
skin = doc['skins'][0]; joints = skin['joints']; jn = [names[j] for j in joints]
IBM = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = {jn[k]: np.linalg.inv(IBM[k]) for k in range(len(jn))}
PR = [p for p in m.primitives if p['skinned']]
X = np.concatenate([p['positions'] for p in PR])
dom = np.concatenate([np.array([jn[p['joints'][i][np.argmax(p['weights'][i])]] for i in range(len(p['positions']))])
                      for p in PR])
FING = ('Index', 'Middle', 'Ring', 'Pinky')


def frame_y(y, hint):
    """rotation matrix whose +Y is y, +Z as close to hint as possible"""
    y = y / np.linalg.norm(y); z = hint - (hint @ y) * y; z /= np.linalg.norm(z); x = np.cross(y, z)
    return np.stack([x, y, z], 1)


new = []


def add(name, parent, pos, Rw):
    B = bind[parent]; Rp = B[:3, :3] / np.linalg.norm(B[:3, :3], axis=0)
    local_t = np.linalg.inv(B) @ np.append(pos, 1.0)
    q = matrix_quaternion(Rp.T @ Rw); q /= np.linalg.norm(q)
    doc['nodes'].append({'name': name, 'translation': [float(v) for v in local_t[:3]], 'rotation': [float(v) for v in q]})
    k = len(doc['nodes']) - 1; doc['nodes'][ni[parent]].setdefault('children', []).append(k)
    Bw = np.eye(4); Bw[:3, :3] = Rw; Bw[:3, 3] = pos
    joints.append(k); new.append(np.linalg.inv(Bw)); return pos


rep = {}
for side, sock in (('R', 'Socket_Palm_Left'), ('L', 'Socket_Palm_Right')):
    hand = f'Bip01 {side} Hand'; wr = bind[hand][:3, 3]
    root = np.mean([X[dom == f'Bip01 {side} {f}1'].mean(0) for f in FING], 0)
    tip = np.mean([X[dom == f'Bip01 {side} {f}3'].mean(0) for f in FING], 0)
    h = root - wr; h /= np.linalg.norm(h)
    curl = tip - root; n = curl - (curl @ h) * h
    if np.linalg.norm(n) < 0.01:   # an open flat hand: the side the thumb tip curls to
        th = X[dom == f'Bip01 {side} Thumb3'].mean(0) - wr; n = th - (th @ h) * h
    n /= np.linalg.norm(n)
    pc = wr + 0.065 * h + 0.03 * n
    if side == 'L':   # the fist: 2 cm beyond the curled fingers along the palm normal
        fv = X[np.array([d.startswith(f'Bip01 {side} ') and any(f in d for f in FING) for d in dom])]
        pc = wr + 0.065 * h + n * (float(((fv - (wr + 0.065 * h)) @ n).max()) + 0.02)
    rep[sock] = add(sock, hand, pc, frame_y(n, h)).round(3).tolist()
wv = X[dom == 'Staff']
c = wv.mean(0); u, s_, vt = np.linalg.svd(wv - c); ax = vt[0]
o = bind['Staff'][:3, 3]            # the fist centre (add_staff.py puts the joint there)
proj = (wv - o) @ ax
if abs(proj.max()) < abs(proj.min()): ax = -ax; proj = -proj   # the orb end is the far one (0.70 against 0.15)
tip = o + ax * (proj.max() - 0.09)
rep['Socket_Staff_Orb'] = add('Socket_Staff_Orb', 'Staff', tip, frame_y(ax, np.array([0.0, 0.0, 1.0]))).round(3).tolist()
allibm = np.concatenate([IBM, np.array(new)]).transpose(0, 2, 1).reshape(-1, 16)
skin['inverseBindMatrices'] = g.append_accessor(allibm.astype(np.float32), 'MAT4')
g.write(Path(dst))
print('SOCKETS', rep)
