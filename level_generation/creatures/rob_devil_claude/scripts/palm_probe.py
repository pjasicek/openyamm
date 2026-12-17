import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]; pr = m.primitives[0]
dom = np.array([jn[j] for j in pr['joints'][np.arange(len(pr['joints'])), pr['weights'].argmax(1)]]).astype(str)
f = json.load(open(sys.argv[2])); h, a, n = (np.array(f[k]) for k in ('palm_h', 'palm_a', 'palm_n'))
W0 = m.world({}); X = pr['positions']
mcp = {k: W0[ix['Bip01 R ' + k + '1']][:3, 3] for k in ('Index', 'Middle', 'Ring', 'Pinky')}
kn = np.mean(list(mcp.values()), 0)
rel = X - kn; hh, aa, nn = rel @ h, rel @ a, rel @ n
print('mcp a', {k: round(float((v - kn) @ a) * 100, 1) for k, v in mcp.items()}, 'mcp n', {k: round(float((v - kn) @ n) * 100, 1) for k, v in mcp.items()})
print('wrist h', round(float((W0[ix['Bip01 R Hand']][:3, 3] - kn) @ h) * 100, 1))
for lab in ['Bip01 R Hand', 'Bip01 R Thumb1', 'Bip01 R Index1', 'Bip01 R Middle1', 'Bip01 R Pinky1']:
    s = dom == lab
    print(lab, s.sum())
# palm-side height map: hand-dominant, bins over h and a
s = np.char.startswith(dom, 'Bip01 R ') & (np.abs(aa) < 0.06) & (hh > -0.12) & (hh < 0.03) & (np.linalg.norm(rel, axis=1) < 0.15)
for hb in np.arange(-0.10, 0.03, 0.01):
    row = []
    for ab in np.arange(-0.05, 0.05, 0.01):
        k = s & (hh >= hb) & (hh < hb + 0.01) & (aa >= ab) & (aa < ab + 0.01)
        row.append(f"{nn[k].max() * 100:5.1f}" if k.any() else '   . ')
    print(f"h {hb * 100:5.0f}", ' '.join(row))
