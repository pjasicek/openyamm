"""Posed LOD0 of a GLB at clip times, written as npz files (co, tri, lab = primitive index) for clay_np.py: a quick
clip check without Blender or a browser. glTF frame (y up). Args: <glb> <out prefix> <clip>:<t0,t1,...> ..."""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model
g = Glb(sys.argv[1]); m = Model(g)
for spec in sys.argv[3:]:
    clip, ts = spec.split(':')
    times = m.clip_times(clip)
    for t in [float(x) for x in ts.split(',')]:
        tt = times[0] + t * (times[-1] - times[0]) if t <= 1.0 else t
        posed = m.skinned_positions(m.world(m.sample(clip, tt)))
        co, tri, lab, off = [], [], [], 0
        for k, (p, tr) in enumerate(posed):
            co.append(p); tri.append(tr + off); lab.append(np.full(len(p), k)); off += len(p)
        out = f'{sys.argv[2]}_{clip}_{t:.2f}.npz'
        np.savez(out, co=np.concatenate(co), tri=np.concatenate(tri), lab=np.concatenate(lab))
        print('POSE', out)
