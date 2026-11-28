"""Left fist = the right fist mirrored: fist_mirror.py <in.glb> <out.glb> <clip prefix>...
The court clips' left-hand finger pose splays the fingers (webbing edges 5.5x rest, hand-stretch gate). The right fist
holds every grip within the gate, so each listed clip's B_L_Finger* rotation channels become the matching B_R_Finger*
channels mirrored across the body's X plane (q_L = (-x, -y, z, w) of q_R; the rig's L/R rest rotations obey this)."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402


def r_name(left):
    right = left.replace('_L_', '_R_')
    return {'B_R_Finger01': 'B_R_Finger0.001', 'B_R_Finger02': 'B_R_Finger0.002'}.get(right, right)


def main():
    src, dst, prefixes = sys.argv[1], sys.argv[2], tuple(sys.argv[3:])
    g = glb_pose.Glb(src)
    nodes = g.json['nodes']
    names = {n.get('name'): i for i, n in enumerate(nodes)}
    lefts = [n for n in names if n and n.startswith('B_L_Finger')]
    flip = np.array([-1.0, -1.0, 1.0, 1.0])
    for anim in g.json['animations']:
        if not anim.get('name', '').startswith(prefixes):
            continue
        rot = {c['target']['node']: c for c in anim['channels'] if c['target']['path'] == 'rotation'}
        for left in lefts:
            li, ri = names[left], names[r_name(left)]
            if ri in rot:
                s = anim['samplers'][rot[ri]['sampler']]
                times = g.accessor(s['input'])
                values = g.accessor(s['output']).astype(np.float32) * flip
                interp = s.get('interpolation', 'LINEAR')
            else:
                q = np.array(nodes[ri].get('rotation', [0, 0, 0, 1]), np.float32) * flip
                times = np.array([[0.0]], np.float32)
                values = q[None]
                interp = 'LINEAR'
            anim['samplers'].append({'input': g.append_accessor(np.asarray(times, np.float32).reshape(-1, 1), 'SCALAR'),
                                     'output': g.append_accessor(values.astype(np.float32), 'VEC4'),
                                     'interpolation': interp})
            sampler = len(anim['samplers']) - 1
            if li in rot:
                rot[li]['sampler'] = sampler
            else:
                anim['channels'].append({'sampler': sampler, 'target': {'node': li, 'path': 'rotation'}})
        print('mirrored', anim['name'])
    g.write(dst)


if __name__ == '__main__':
    main()
