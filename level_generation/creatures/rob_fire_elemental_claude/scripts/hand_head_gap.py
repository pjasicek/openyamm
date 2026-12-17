"""Per frame of a clip (24 fps): the smallest distance from each hand's vertices (mostly on hand or finger joints) to
the head's vertices (Head weight > 0.9) and between the two hands, of the LOD0 body, skinned in numpy. Negative is not measured (distance only):
a gap under ~15 mm means the fingers touch or enter the face. Usage: hand_head_gap.py <glb> <clip>"""
import sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/scripts')
from glb import Glb  # noqa: E402
from cage_clear_lib import pose_mats, skinned  # noqa: E402

g = Glb(sys.argv[1]); clip = sys.argv[2]; d = g.doc
mats, prims, names = pose_mats(g, 'rest', 0)
node = next(n for n in d['nodes'] if 'skin' in n and 'mesh' in n)
jn = [d['nodes'][j]['name'] for j in d['skins'][node['skin']]['joints']]
p = prims[0]
J = g.accessor(p['attributes']['JOINTS_0']).astype(int); W = g.accessor(p['attributes']['WEIGHTS_0'])
top = J[np.arange(len(J)), W.argmax(1)]
topn = np.array([jn[j] for j in top])
head = (topn == 'Head') & (W.max(1) > 0.9)
hands = {s: np.array([n.startswith(s + 'Hand') for n in topn]) for s in ('Left', 'Right')}
anim = next(a for a in d['animations'] if a['name'] == clip)
dur = max(g.accessor(s['input'])[-1] for s in anim['samplers'])
for t in np.arange(0, dur + 1e-6, 1 / 24):
    mats, prims, _ = pose_mats(g, clip, t)
    X = skinned(g, p, mats)
    tree = cKDTree(X[head])
    hh = cKDTree(X[hands["Right"]]).query(X[hands["Left"]])[0].min() * 1000
    gaps = {s: tree.query(X[m])[0].min() * 1000 for s, m in hands.items()}
    print(f"{t:5.3f}  L {gaps['Left']:6.1f}  R {gaps['Right']:6.1f}  hands {hh:6.1f}")
