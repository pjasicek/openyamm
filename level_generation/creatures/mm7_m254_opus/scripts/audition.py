"""Donor clips on our own body, as they are: audition.py out.png view key[:t0:t1] ... (8 pictures per row)"""
import sys
from posed import *
rows = []
for a in sys.argv[3:]:
    q = a.split(':'); c = load(q[0]); t0, t1 = (float(q[1]), float(q[2])) if len(q) > 2 else (0, c['t'][-1]); R, root = sample(c, np.linspace(t0, t1, 8)); root[:, :2] -= root[0, :2]
    for s in 'LR':
        for k in KIDS[ix[f'B_{s}_Hand']]: R[:, k] = R[:, par[k]] @ BR[par[k]].T @ BR[k]
    rolls(R); halves(R); p = fk(R, root); v = skin(R, p); v[..., 2] -= np.percentile(v[..., 2].min(1), 30)
    vw = shot.DIR[sys.argv[2]]; rows.append(shot.hcat([shot.small(shot.view([(x, FC, MATS)], vw, h=640, ao=3, box=(-1.0, 1.0, -.1, 2.1))) for x in v], 2)); print(q[0], c['t'][-1])
shot.save(shot.vcat(rows), sys.argv[1])
