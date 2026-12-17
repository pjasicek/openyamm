"""Pickaxe probe over a clip: per sample time the pickaxe's lowest point (cm), the hand height, the haft direction and
the deepest pickaxe point inside the mesh with the joint it is nearest. Usage: prop_probe.py <glb> <pickaxe glb> <clip> [fps]"""
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

SRC, PICK, CLIP = sys.argv[1:4]
FPS = float(sys.argv[4]) if len(sys.argv) > 4 else 12
g = Glb(SRC)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
pk = Glb(PICK)
pa = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
pp = pa[np.linalg.norm(pa, axis=1) > 0.09]
dom = np.concatenate([p['joints'][np.arange(len(p['joints'])), np.argmax(p['weights'], 1)] for p in m.primitives])
domn = np.array([jn[k] for k in dom])
low_r = np.array([n.startswith('B_R_') and any(a in n for a in ('Forearm', 'Hand', 'Finger')) for n in domn])
sock, hand = names.index('Sword_R'), names.index('B_R_Hand')
for t in np.arange(0, m.clip_times(CLIP)[-1] + 1e-9, 1 / FPS):
    W = m.world(m.sample(CLIP, float(t)))
    S = W[sock]
    qa = pa @ S[:3, :3].T + S[:3, 3]
    q = pp @ S[:3, :3].T + S[:3, 3]
    sk = m.skinned_positions(W)
    pts = np.concatenate([p for p, _ in sk])
    nrm = np.zeros_like(pts)
    off = 0
    for p, tr in sk:
        fn = np.cross(p[tr[:, 1]] - p[tr[:, 0]], p[tr[:, 2]] - p[tr[:, 0]])
        for k in range(3):
            np.add.at(nrm, tr[:, k] + off, fn)
        off += len(p)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    o = np.nonzero(~low_r)[0]
    d, i = cKDTree(pts[o]).query(q)
    sd = np.einsum('ij,ij->i', q - pts[o][i], nrm[o][i])
    ins = (sd < 0) & (d < 0.06)
    deep = (-sd[ins]).max() if ins.any() else 0
    who = domn[o[i[ins][np.argmax(-sd[ins])]]] if ins.any() else '-'
    print(f't {t:5.2f} low {qa[:, 1].min() * 100:6.1f} hand_y {W[hand][1, 3] * 100:5.1f} '
          f'haft {np.round(S[:3, 1], 2)} inside {deep * 100:4.1f} {who}')
