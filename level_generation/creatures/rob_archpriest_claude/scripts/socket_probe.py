"""Binding numbers from the runtime GLB: standing heights (head top without halo and wings, halo top, wing top) at
Standing t=0, and the palm socket offsets: the point between the Hand joint and the Middle1 joint (palm centre) in the
Hand node's local frame. Args: <glb>"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
g = Glb(Path(sys.argv[1])); m = Model(g); names = [n.get('name') or '' for n in g.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
W = m.world(m.sample('Standing', 0.0)); pr = m.primitives[0]
pos = m.skinned_positions(W)[0][0]
dom = np.array([names[m.joints[j]] for j in pr['joints'][np.arange(len(pr['joints'])), pr['weights'].argmax(1)]])
wing = np.char.startswith(dom.astype(str), 'Wing_')
head = dom == 'Bip01 Head'
# halo: head-weighted vertices behind the head centre by more than 12 cm
hc = W[ix['Bip01 Head']][:3, 3]
halo = head & (pos[:, 2] < hc[2] - 0.12)
body = ~wing & ~halo
out = {'floor_y': round(float(pos[:, 1].min()), 4), 'head_top': round(float(pos[body, 1].max()), 4),
       'halo_top': round(float(pos[halo, 1].max()), 4) if halo.any() else None, 'wing_top': round(float(pos[wing, 1].max()), 4)}
W0 = m.world({})
for S in 'LR':
    h, mid = ix[f'Bip01 {S} Hand'], ix[f'Bip01 {S} Middle1']
    p = (W0[h][:3, 3] + W0[mid][:3, 3]) / 2
    loc = np.linalg.inv(W0[h]) @ np.r_[p, 1]
    out[f'palm_{S}'] = {'node': f'Bip01 {S} Hand', 'offset': [round(float(v), 4) for v in loc[:3]], 'world_x': round(float(p[0]), 3)}
top = np.argsort(-pos[body, 1])[:5]; out["body_top_verts"] = [[round(float(v), 3) for v in pos[body][i]] + [str(dom[body][i])] for i in top]
print(json.dumps(out))
