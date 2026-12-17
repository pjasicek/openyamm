"""Vertical extent (model units) of a GLB's first skinned mesh over a clip's keys: lowest and highest point, and the
head joint height at t 0. Args: <glb> <clip>"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
model = Model(Glb(Path(sys.argv[1]))); clip = sys.argv[2]
names = [n.get('name') for n in model.glb.json['nodes']]
lo, hi = 9e9, -9e9
for t in np.linspace(0, max(model.clip_times(clip)), 25):
    w = model.world(model.sample(clip, float(t)))
    X = model.skinned_positions(w)[0][0]
    lo = min(lo, X[:, 1].min()); hi = max(hi, X[:, 1].max())
w0 = model.world(model.sample(clip, 0.0))
print(clip, 'lowest %.3f highest %.3f head joint %.3f' % (lo, hi, w0[names.index('Bip01 Head')][1, 3]))
