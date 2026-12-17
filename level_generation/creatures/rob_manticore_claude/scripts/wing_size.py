"""Wing size against the body, as the coordinator compares it with Maestro's standing views (xm1097 views 0 and 2):
in the clip's first frame, the withers height (the wing roots' joint height over the floor), the tip height above the
back (top wing point minus the withers) and the span (wing x extent), each over the withers height; also the
membrane's length along the body (wing z extent) over the body's length (body z extent without the tail).
Usage: wing_size.py <glb> [clip] [scale]   (scale: preview a uniform wing scale about each root joint)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
clip = sys.argv[2] if len(sys.argv) > 2 else 'Standing'
s = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
m = body.model
nb = len(m.primitives[0]['positions'])
nw = len(m.primitives[1]['positions'])
t0 = ecg.frames(m, clip, 30)[0]
local = m.sample(clip, float(t0))
world = m.world(local)
V = np.concatenate([p for p, _ in m.skinned_positions(world)])
names = body.names
root = {sd: world[names.index(f'Wing_{sd}_1')][:3, 3] for sd in 'LR'}
W = V[nb:nb + nw].copy()
if s != 1.0:
    side = np.where(W[:, 0] >= 0, 'L', 'R')
    for sd in 'LR':
        k = side == sd
        W[k] = root[sd] + s * (W[k] - root[sd])
B = V[:nb]
floor = float(V[:, 1].min())
withers = float(np.mean([root[sd][1] for sd in 'LR'])) - floor
tip = float(W[:, 1].max()) - floor - withers
span = float(W[:, 0].max() - W[:, 0].min())
# body length: body vertices below the withers + 10 % (the tail curls up over the back)
low_body = B[B[:, 1] - floor < withers * 1.1]
blen = float(low_body[:, 2].max() - low_body[:, 2].min())
wlen = float(W[:, 2].max() - W[:, 2].min())
print(f'{Path(sys.argv[1]).name} {clip} wing scale {s}: withers {withers:.3f} m; tip above back {tip:.3f} '
      f'({tip / withers:.2f} x withers); span {span:.3f} ({span / withers:.2f} x withers); membrane length {wlen:.3f}, '
      f'body length {blen:.3f} ({wlen / blen:.2f})')
