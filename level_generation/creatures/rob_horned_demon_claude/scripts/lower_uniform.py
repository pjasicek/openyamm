#!/usr/bin/env python3
"""Lower every key of a clip by ONE amount: the height of its lowest skinned point over the whole clip (floor_fix.py
only raises). For MM9 GEZZAMPT's Running on our longer legs: the lowest point never came under +6 cm, so the run
floated, while MM9's own touches y = 0 and lifts up to 7 cm in its flight phase; one constant offset keeps that phase.
The root joints' translation keys move in their parent's space. Args: <in glb> <out glb> <clip> [clip ...]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
from pygltflib import GLTF2
IN, OUT, CLIPS = sys.argv[1], sys.argv[2], sys.argv[3:]
m = Model(Glb(IN))
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())
rep = {}
for clip in CLIPS:
    times = m.clip_times(clip)
    low = min(m.lowest(clip, t) for t in times)
    if low <= 0.001:
        rep[clip] = 0.0
        continue
    an = next(a for a in g.animations if a.name == clip)
    W0 = m.world(m.sample(clip, times[0]))
    for root in m.root_joints:
        ch = next(c for c in an.channels if c.target.node == root and c.target.path == 'translation')
        acc = g.accessors[an.samplers[ch.sampler].output]; bv = g.bufferViews[acc.bufferView]
        off = (bv.byteOffset or 0) + (acc.byteOffset or 0)
        tr = np.frombuffer(bytes(blob[off:off + 12 * acc.count]), 'f4').reshape(-1, 3).copy()
        par = m.parent[root]
        M = W0[par][:3, :3] if par >= 0 else np.eye(3)
        tr += np.linalg.solve(M, np.array([0.0, -low, 0.0]))
        blob[off:off + tr.nbytes] = tr.astype('f4').tobytes()
    rep[clip] = round(low, 4)
g.set_binary_blob(bytes(blob)); g.save(OUT)
print('LOWER ' + json.dumps(rep))
