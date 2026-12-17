"""Do the arms or the staff go into the horns? Per clip (every 1/48 s), the vertices of the arms and hands (both sides)
and of the staff are carried into the head's rest frame (the horns are rigid on Bip01 Head) and tested against the horn
tubes of horn_mesh.py (centreline and radius): depth = radius - distance to the centreline. Reports the deepest per
clip and the number of frames over 1 cm.
Usage: horn_clear.py <glb with the staff>"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model
from horn_mesh import centreline

m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; jn = [names[j] for j in m.joints]
head = names.index('Bip01 Head'); Bh = np.linalg.inv(m.inverse_binds[m.joints.index(head)])
C, Rr = [], []
for side in ('right', 'left'):
    c, r, _ = centreline(side, 200)
    C.append(np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)); Rr.append(r)    # Blender lifted -> glTF rest
C = np.concatenate(C); Rr = np.concatenate(Rr); tree = cKDTree(C)
KEYS = ('Forearm', 'UpperArm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
prims = [p for p in m.primitives if p['skinned']]
sel = []
for p in prims:
    dom = [jn[p['joints'][i][np.argmax(p['weights'][i])]] for i in range(len(p['positions']))]
    sel.append(np.array([d == 'Staff' or (d.startswith('Bip01 ') and any(k in d for k in KEYS)) for d in dom]))
for clip in m.clips:
    ts = m.clip_times(clip); ts = np.arange(ts[0], ts[-1] + 1e-6, 1 / 48)
    worst, wt, over = 0.0, None, 0
    for t in ts:
        W = m.world(m.sample(clip, float(t))); posed = m.skinned_positions(W)
        M = Bh @ np.linalg.inv(W[head])
        d_frame = 0.0
        for (pts, _), s in zip(posed, sel):
            if not s.any(): continue
            q = (np.c_[pts[s], np.ones(s.sum())] @ M.T)[:, :3]
            dist, k = tree.query(q)
            d_frame = max(d_frame, float((Rr[k] - dist).max()))
        if d_frame > worst: worst, wt = d_frame, t
        over += d_frame > 0.01
    print(f'{clip:13s} deepest into a horn {worst * 100:5.1f} cm at {wt}  frames over 1 cm {over}')
