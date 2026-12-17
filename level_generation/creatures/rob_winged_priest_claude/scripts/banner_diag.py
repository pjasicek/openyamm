#!/usr/bin/env python3
"""Diagnosis for banner_check.py failures: per clip, at the worst key, which body vertices (by dominant joint) lie
behind the banner vertices that are through the body, the banner vertex's chain height (rest z) and side, and the
banner motion relative to Socket_Back (largest key-to-key jump in the socket frame).
Usage: banner_diag.py <glb>"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

g = Glb(Path(sys.argv[1]))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
sbi = names.index('Socket_Back')
W_rest = m.world({})[sbi]
body_p, ban_p = m.primitives[0], m.primitives[1]
dom = np.array([jn[body_p['joints'][v][np.argmax(body_p['weights'][v])]] for v in range(len(body_p['positions']))])
rest_ban = ban_p['positions']
for clip in m.clips:
    worst = (0, None, None)
    prevq = None
    jump = 0.0
    for t in m.clip_times(clip):
        W = m.world(m.sample(clip, t))
        posed = m.skinned_positions(W)
        body, ban = posed[0][0], posed[1][0]
        S = W[sbi] @ np.linalg.inv(W_rest)
        Si = np.linalg.inv(S)
        qb = body @ Si[:3, :3].T + Si[:3, 3]
        qn = ban @ Si[:3, :3].T + Si[:3, 3]
        if prevq is not None:
            jump = max(jump, float(np.linalg.norm(qn - prevq, axis=1).max()))
        prevq = qn
        # body vertices within 3 cm (xy) of a banner vertex and behind it (more negative z)
        hits = Counter()
        depth = 0.0
        where = None
        for vi in range(0, len(qn), 2):
            dxy = np.linalg.norm(qb[:, :2] - qn[vi, :2], axis=1)
            near = np.where((dxy < 0.04) & (qb[:, 2] < qn[vi, 2] - 0.005))[0]
            if len(near):
                dd = float(qn[vi, 2] - qb[near, 2].min())
                hits.update(dom[near])
                if dd > depth:
                    depth = dd
                    where = np.round(rest_ban[vi], 3).tolist()
        if depth > worst[0]:
            worst = (depth, t, hits.most_common(4), where)
    print(f'{clip:9s} rel jump {jump*100:5.1f} cm  worst {worst[0]*100:5.1f} cm at {worst[1]}  joints {worst[2]} banner rest point {worst[3] if len(worst) > 3 else None}')
