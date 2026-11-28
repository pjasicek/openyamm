#!/usr/bin/env python3
"""Sample times and the haft stand-in (from Socket_Scythe, 1.25 x the standing height, blade end up the +Y axis,
butt 0.3 m behind the grip) for the clip film sheet; writes work/body/sheet_poses.json for pl_sheet_blender.py."""
import json

import numpy as np

from pl_common import WORK, glb_pose, idx, unit

CLIPS = ['PL_Standing', 'PL_Walking', 'PL_Running', 'PL_Attack', 'PL_Strike', 'PL_Hit', 'PL_Death', 'PL_Dead',
         'PL_Fidget', 'PL_Roar']
IMPACT = {'PL_Attack': 0.729, 'PL_Strike': 1.167}


def main():
    g = glb_pose.Glb(WORK / 'hh_pitlord_body.glb')
    m = glb_pose.Model(g)
    ti = idx(g)
    height = json.loads((WORK / 'finish_report.json').read_text())['standing_height']
    out = []
    for c in CLIPS:
        L = m.clip_times(c)[-1]
        ts = list(np.linspace(0, L, 6)[:-1]) + [L]
        if c in IMPACT:
            ts = sorted(set([0, L * 0.2, L * 0.38, IMPACT[c], L * 0.75, L]))
        if c == 'PL_Dead':
            ts = [0.0]
        for t in ts:
            W = m.world(m.sample(c, t))
            S = W[ti['Socket_Scythe']]
            a = unit(S[:3, 1])
            o = S[:3, 3]
            out.append({'clip': c, 't': round(float(t), 3), 'a': (o - a * 0.3).tolist(),
                        'b': (o + a * (1.25 * height - 0.3)).tolist()})
    (WORK / 'sheet_poses.json').write_text(json.dumps(out))
    print(len(out))


if __name__ == '__main__':
    main()
