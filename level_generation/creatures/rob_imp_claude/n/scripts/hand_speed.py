"""Peak hand speed time per clip (both hands, 120 Hz sampling), for the binding's impact and release times.
Args: <glb> <clip> ..."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
model = Model(Glb(Path(sys.argv[1])))
names = [n.get('name') for n in model.glb.json['nodes']]
for clip in sys.argv[2:]:
    ts = np.arange(0, max(model.clip_times(clip)) + 1e-6, 1 / 120)
    for side in ('L', 'R'):
        j = names.index('Bip01 %s Hand' % side)
        P = np.array([model.world(model.sample(clip, float(t)))[j][:3, 3] for t in ts])
        v = np.linalg.norm(np.diff(P, axis=0), axis=1) * 120
        k = int(v.argmax())
        print(clip, side, 'peak %.2f m/s at %.3f s (clip %.2f s)' % (v[k], ts[k + 1], ts[-1]))
