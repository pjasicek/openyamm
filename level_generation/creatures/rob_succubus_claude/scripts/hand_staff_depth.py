"""How deep do hand (or other) vertices go into the staff? Vertices of the joints matching PREFIX and KEYS (env) are
carried into the Staff joint frame and tested against the turned profile of add_staff.py (radius 7.3 mm x factor).
Usage: [PREFIX=..] [KEYS=a,b] hand_staff_depth.py <glb> <clip> <time> [<clip> <time> ...]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model
PROFILE = [(-0.150, 0.0), (-0.147, 1.3), (-0.140, 2.2), (-0.128, 2.4), (-0.116, 2.0), (-0.108, 1.1), (-0.100, 1.0), (0.080, 1.0), (0.084, 1.6), (0.300, 1.6), (0.304, 1.0), (0.480, 1.0), (0.520, 2.2), (0.548, 3.6), (0.556, 4.8), (0.580, 6.6), (0.610, 7.2), (0.640, 6.6), (0.662, 4.6), (0.672, 2.0), (0.700, 0.0)]
ps = np.array([p[0] for p in PROFILE]); pr = np.array([p[1] for p in PROFILE]) * 0.0073
import os
PREFIX = os.environ.get('PREFIX', 'Bip01 L '); KEYS = os.environ.get('KEYS', 'Hand,Finger,Thumb,Index,Middle,Ring,Pinky').split(',')
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; jn = [names[j] for j in m.joints]
staff = names.index('Staff')
prims = [p for p in m.primitives if p['skinned']]
for clip, t in [(c, float(x)) for c, x in zip(sys.argv[2::2], sys.argv[3::2])]:
    W = m.world(m.sample(clip, t)); posed = m.skinned_positions(W)
    Ws = W[staff]; R = Ws[:3, :3] / np.linalg.norm(Ws[:3, :3], axis=0); o = Ws[:3, 3]
    for (pts, tri), p in zip(posed, prims):
        dom = np.array([jn[p['joints'][i][np.argmax(p['weights'][i])]] for i in range(len(pts))])
        sel = np.array([d.startswith(PREFIX) and any(k in d for k in KEYS) for d in dom])
        if not sel.any(): continue
        q = (pts[sel] - o) @ R          # staff joint frame, axis = local y?
        for axis in (1,):
            s = q[:, axis]; rad = np.linalg.norm(np.delete(q, axis, 1), axis=1)
            prof = np.interp(s, ps, pr, left=0, right=0)
            depth = prof - rad
            k = np.argmax(depth)
            print(clip, t, 'max depth cm %.2f at s %.3f rad %.3f prof %.3f joint %s, n inside %d' % (depth[k] * 100, s[k], rad[k], prof[k], dom[sel][k], (depth > 0.003).sum()))
