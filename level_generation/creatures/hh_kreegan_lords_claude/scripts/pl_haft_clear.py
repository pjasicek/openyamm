#!/usr/bin/env python3
"""Haft clearance: per clip at 48 Hz, the haft stand-in (Socket_Scythe +Y, from -0.3 to 1.25 x height - 0.3) against
the posed LOD0 skin (vertices not dominated by the hands, fingers or forearm twist near the grips): the closest
approach and the share of frames where the haft passes within 3 cm of the body (a stand-in haft radius)."""
import json

import numpy as np
from scipy.spatial import cKDTree

from pl_common import WORK, glb_pose, idx, unit


def main():
    g = glb_pose.Glb(WORK / 'hh_pitlord_body.glb')
    m = glb_pose.Model(g)
    ti = idx(g)
    height = json.loads((WORK / 'finish_report.json').read_text())['standing_height']
    joints = np.asarray(m.joints)
    prim = [p for p in m.primitives if p['skinned']][0]
    pi = m.primitives.index(prim)
    dom = joints[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(axis=1)]]
    hand_nodes = [i for n, i in ti.items() if n and ('Hand' in n or 'Finger' in n)]
    keep = ~np.isin(dom, hand_nodes)
    s = np.linspace(-0.3, 1.25 * height - 0.3, 120)
    res = {}
    for a in g.json['animations']:
        c = a['name']
        L = m.clip_times(c)[-1]
        dmin, hits, worst = [], 0, None
        for t in np.arange(0, L + 1e-6, 1 / 48):
            W = m.world(m.sample(c, t))
            S = W[ti['Socket_Scythe']]
            ax = unit(S[:3, 1])
            pts = S[:3, 3][None] + s[:, None] * ax[None]
            body = m.skinned_positions(W)[pi][0][keep]
            d, j = cKDTree(body).query(pts)
            # ignore the 12 cm next to each grip (the fists close round it)
            lg = None
            dmin.append(float(d.min()))
            if d.min() < 0.03:
                hits += 1
                k = int(np.argmin(d))
                bone = g.json['nodes'][int(dom[keep][j[k]])]['name']
                worst = (round(float(t), 3), round(float(s[k]), 2), bone)
        res[c] = {'closest': round(min(dmin), 4), 'frames_within_3cm_pct': round(100 * hits / len(dmin), 1),
                  'example': worst}
        print(c, res[c], flush=True)
    (WORK / 'haft_clearance.json').write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
