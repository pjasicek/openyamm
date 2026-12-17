"""Close the druid's right hand round the spear where offhand_grip.py pins it to the shaft in Attack (by eye the base
fingers only hook over the shaft: a loose claw, though the gate's wraps pass).

1. ref: a copy of the GLB with one more clip, RefGrip, the Attack pose at --ref-t held still (two keys), so the grip
   lane's solver (rise_of_baa/scripts/fist_solve_rob.py, --side R, its reference pose = a clip at t=0) sees the hand
   on the shaft; run the solver on that copy (no --place: the spear does not move).
2. merge: the solved right-finger local rotations (read from the solver's output at RefGrip 0 s) become the finger
   keys of --clip on the 48 fps gate grid inside --window (the frames offhand_grip.py pins), the clip's own keys
   outside it; every other clip, the rest pose and the skin stay as in <in glb>; the RefGrip clip is not written.

Usage: offhand_fist.py ref <in glb> <ref glb> --ref-t 0.40
       offhand_fist.py merge <in glb> <solved glb> <out glb> --clip Attack --window 0.18,1.07 [--side R] [--fps 48]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('mode', choices=['ref', 'merge'])
ap.add_argument('files', nargs='+')
ap.add_argument('--ref-t', type=float, default=0.40)
ap.add_argument('--clip', default='Attack')
ap.add_argument('--window', default='0.18,1.07')
ap.add_argument('--side', default='R')
ap.add_argument('--fps', type=float, default=48.0)
a = ap.parse_args()

if a.mode == 'ref':
    src, out = a.files
    g = Glb(Path(src))
    m = Model(g)
    loc = m.sample(a.clip, a.ref_t)
    an = g.json['animations'][m.clips[a.clip]]
    tin = g.append_accessor(np.array([[0.0], [1.0 / 24]]), 'SCALAR')
    new = {'name': 'RefGrip', 'channels': [], 'samplers': []}
    for ch in an['channels']:
        node, path = ch['target']['node'], ch['target']['path']
        if path == 'weights':
            continue
        v = np.asarray(loc.get(node, m.rest[node])[{'translation': 0, 'rotation': 1, 'scale': 2}[path]], float)
        new['samplers'].append({'input': tin, 'output': g.append_accessor(np.array([v, v]),
                                                                          'VEC4' if path == 'rotation' else 'VEC3'),
                                'interpolation': 'LINEAR'})
        new['channels'].append({'sampler': len(new['samplers']) - 1, 'target': {'node': node, 'path': path}})
    g.json['animations'].append(new)
    g.write(out)
    print('WROTE', out, 'RefGrip =', a.clip, a.ref_t, 's,', len(new['channels']), 'channels')
    sys.exit(0)

src, solved, out = a.files
g = Glb(Path(src))
m = Model(g)
gs = Model(Glb(Path(solved)))
names = [n.get('name') for n in g.json['nodes']]
fingers = [i for i, nm in enumerate(names) if nm and nm.startswith(f'B_{a.side}_Finger')]
sol = gs.sample('RefGrip', 0.0)
q_fist = {j: np.asarray(sol.get(j, gs.rest[j])[1], float) for j in fingers}
w0, w1 = (float(x) for x in a.window.split(','))
end = m.clip_times(a.clip)[-1]
T = np.linspace(0.0, end, max(2, int(round(end * a.fps)) + 1))
an = g.json['animations'][m.clips[a.clip]]
tin = g.append_accessor(T[:, None], 'SCALAR')
inside = (T >= w0) & (T <= w1)
for j in fingers:
    qs = []
    for t, ins in zip(T, inside):
        qs.append(q_fist[j] if ins else np.asarray(m.sample(a.clip, float(t)).get(j, m.rest[j])[1], float))
    qs = np.array(qs)
    for k in range(1, len(qs)):
        if qs[k] @ qs[k - 1] < 0:
            qs[k] = -qs[k]
    an['samplers'].append({'input': tin, 'output': g.append_accessor(qs, 'VEC4'), 'interpolation': 'LINEAR'})
    ch = next((c for c in an['channels'] if c['target']['node'] == j and c['target']['path'] == 'rotation'), None)
    if ch is None:
        an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': j, 'path': 'rotation'}})
    else:
        ch['sampler'] = len(an['samplers']) - 1
g.write(out)
print('WROTE', out, len(fingers), 'finger joints, fist on', int(inside.sum()), 'of', len(T), 'keys of', a.clip)
