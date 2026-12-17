"""Lane F1: per clip, the largest hand turn relative to the forearm (from Standing 0) and where; the prop axis angle to
the forearm range. Usage: wrist_all.py <glb> <socket> [--side R] [--axis 0,1,0]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

glb, sock = sys.argv[1:3]
side = 'L' if '--side' in sys.argv and sys.argv[sys.argv.index('--side') + 1] == 'L' else 'R'
axis = np.array([float(x) for x in sys.argv[sys.argv.index('--axis') + 1].split(',')]) if '--axis' in sys.argv \
    else np.array([0, 1.0, 0])
g = Glb(glb)
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
pfx = next(p for p in (f'Bip01 {side} ', f'B_{side}_', f'Bip02 {side} ') if p + 'Hand' in ni)
hand, fore = ni[pfx + 'Hand'], ni[pfx + 'Forearm']
s = ni[sock] if sock in ni else None


def rotn(M):
    R = M[:3, :3]
    return R / np.linalg.norm(R, axis=0, keepdims=True)


W0 = m.world(m.sample('Standing', 0.0))
rel0 = rotn(W0[fore]).T @ rotn(W0[hand])
for clip in m.clips:
    dur = m.clip_times(clip)[-1]
    best, bt, angs = 0.0, 0.0, []
    for t in np.linspace(0, dur, max(2, int(round(dur * 48)) + 1)):
        W = m.world(m.sample(clip, float(t)))
        d = rel0.T @ (rotn(W[fore]).T @ rotn(W[hand]))
        wr = np.degrees(np.arccos(np.clip((np.trace(d) - 1) / 2, -1, 1)))
        if wr > best:
            best, bt = wr, t
        if s is not None:
            blade = rotn(W[s]) @ axis
            farm = W[hand][:3, 3] - W[fore][:3, 3]
            angs.append(np.degrees(np.arccos(np.clip(blade @ farm / np.linalg.norm(farm), -1, 1))))
    extra = f' prop-forearm {min(angs):5.1f}..{max(angs):5.1f}' if angs else ''
    print(f'{clip:12s} wrist max {best:5.1f} deg at {bt:.3f} s{extra}')
