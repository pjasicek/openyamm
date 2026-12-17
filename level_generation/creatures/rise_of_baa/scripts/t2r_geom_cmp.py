#!/usr/bin/env python3
"""T -> R phase, lane B1: what the installed T export changed against its base, per mesh primitive: positions,
indices, joints, weights, UVs (equal or how far apart), plus node rest transforms that differ (sockets moved by grip
fixes) and the clip names. Decides whether the R layout can be made on the base (same triangles and positions) and
what must be carried from the T export afterwards (weights, socket rests, clips).

    t2r_geom_cmp.py <base.glb> <t.glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_prophet_claude' / 'scripts'))
from glb import Glb  # noqa: E402

a, b = Glb(sys.argv[1]), Glb(sys.argv[2])
da, db = a.doc, b.doc
for mi, (ma, mb) in enumerate(zip(da['meshes'], db['meshes'])):
    for pi, (pa, pb) in enumerate(zip(ma['primitives'], mb['primitives'])):
        out = []
        for key in ('POSITION', 'JOINTS_0', 'WEIGHTS_0', 'TEXCOORD_0', 'NORMAL'):
            if key not in pa['attributes'] or key not in pb['attributes']:
                out.append(f'{key} missing')
                continue
            xa = np.asarray(a.accessor(pa['attributes'][key]), np.float64)
            xb = np.asarray(b.accessor(pb['attributes'][key]), np.float64)
            if xa.shape != xb.shape:
                out.append(f'{key} shape {xa.shape} vs {xb.shape}')
            elif not np.array_equal(xa, xb):
                rows = np.any(xa != xb, axis=1).sum()
                out.append(f'{key} {rows} rows differ (max {np.abs(xa - xb).max():.4g})')
        ia = np.asarray(a.accessor(pa['indices']))
        ib = np.asarray(b.accessor(pb['indices']))
        if ia.shape != ib.shape or not np.array_equal(ia, ib):
            out.append('indices differ')
        print(f'mesh {mi} {ma.get("name")} prim {pi}:', '; '.join(out) if out else 'identical')
na = {n.get('name'): n for n in da['nodes']}
for n in db['nodes']:
    m = na.get(n.get('name'))
    if m is None:
        print('node only in T:', n.get('name'))
        continue
    for k, d in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1])):
        x, y = np.array(m.get(k, d)), np.array(n.get(k, d))
        if np.abs(x - y).max() > 1e-6:
            print(f'node {n.get("name")} {k}: base {x.round(5).tolist()} T {y.round(5).tolist()}')
print('clips base:', [x['name'] for x in da.get('animations', [])])
print('clips T   :', [x['name'] for x in db.get('animations', [])])
