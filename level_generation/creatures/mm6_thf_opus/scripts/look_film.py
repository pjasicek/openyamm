"""look_film.py <in.glb> <out.glb>: a copy with the clips Look0..Look5: Standing with the head at the limits of the binding (yaw 40, up 20, down 8; neck and head share the turn as in the game). Only for film.py (VIEWS=look)."""
import json, math, sys; from pathlib import Path; import numpy as np; from scipy.spatial.transform import Rotation as Q
sys.path.insert(0, str(Path(__file__).resolve().parent / 'reduce')); from glblib import Glb
TURNS = [(40, 20), (-40, 20), (40, -8), (-40, -8), (0, 20), (0, -8)]; g = Glb(sys.argv[1]); N = g.d['nodes']; ix = {n['name']: i for i, n in enumerate(N)}; nk, hd = ix['Bip01 Neck'], ix['Bip01 Head']; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; assert par[hd] == nk
fr = g.frame('Standing', .5); _, W = g.pose(fr); R = {i: m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0) for i, m in W.items()}; A = g.clip('Standing'); tm = g.add([[0.], [1.]], 'SCALAR', mm=True)
for i, (y, p) in enumerate(TURNS):
    h = Q.from_rotvec(Q.from_matrix((Q.from_euler('y', y, degrees=True) * Q.from_euler('x', -p, degrees=True)).as_matrix()).as_rotvec() / 2).as_matrix(); L = {nk: R[par[nk]].T @ h @ R[nk], hd: R[nk].T @ h @ R[hd]}; an = dict(name=f'Look{i}', channels=json.loads(json.dumps(A['channels'])), samplers=[])
    for c in an['channels']:
        s = A['samplers'][c['sampler']]; v = fr[c['target']['node']][c['target']['path']]
        if c['target']['node'] in L and c['target']['path'] == 'rotation': v = Q.from_matrix(L[c['target']['node']]).as_quat()
        c['sampler'] = len(an['samplers']); an['samplers'].append(dict(input=tm, output=g.add(np.array([v, v]), g.d['accessors'][s['output']]['type']), interpolation='LINEAR'))
    g.d['animations'].append(an)
g.write(sys.argv[2]); print('wrote', sys.argv[2])
