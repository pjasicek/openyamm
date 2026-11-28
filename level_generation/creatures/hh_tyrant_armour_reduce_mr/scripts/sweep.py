#!/usr/bin/env python3
"""MeshLab parameter sweep on one part: chart escapes (reduction_uv_audit Charts, source LOD0 wedge UVs at the
texture size, dilation 2, frac 0.02) and surface error per setting. sweep.py <part> group=ratio..."""
import itertools
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
import reduce as R
import groups as G
from reduction_uv_audit import Charts
from meshdist import closest, sample_surface
part = sys.argv[1]
ratios = dict(G.RATIOS[part])
for kv in sys.argv[2:]:
    k, v = kv.split('='); ratios[k] = float(v)
V, F, wuv, *_ = R.load_source(part)
gid, names = G.groups(part, V, F)
L = float(np.ptp(V, 0).max())
ch = Charts([(wuv, np.arange(len(wuv)).reshape(-1, 3))], (2048, 2048), 2)
for ew, opt, q in itertools.product([1.0, 4.0, 16.0], [True, False], [0.3]):
    R.MLARGS.update(extratcoordw=ew, optimalplacement=opt, qualitythr=q)
    nv, nf, nu, wo = R.collapse(part, V, F, wuv, gid, names, ratios, np.zeros(len(F), bool))
    bad, off, cross, dist = ch.test(nu, np.arange(len(nu)).reshape(-1, 3), 0.02)
    e, _, _ = closest(V, nv, nf)
    pts, _ = sample_surface(V, F, n=20000)
    es, _, _ = closest(pts, nv, nf)
    print(f'ew {ew:5.1f} opt {opt!s:5s} q {q}: faces {len(nf)} escapes {int(bad.sum())} (off {int((off>0.02).sum())}) '
          f'src p99 {np.percentile(e, 99)/L*100:.3f} % max {max(e.max(), es.max())/L*100:.3f} % mean {es.mean()/L*100:.4f} %')
