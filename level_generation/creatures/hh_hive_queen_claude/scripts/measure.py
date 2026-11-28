"""Numbers for the rig: sac sphere fit, torso slices, arm path, back surface. Args: <queen st glb>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import args, out, reset, import_glb, mesh_objects, components, verts
reset(); import_glb(args()[0]); o = mesh_objects()[0]
co = np.array([o.matrix_world @ v.co for v in o.data.vertices]); comps = components(o); c0 = comps[0]
P = co[c0]
# sac: lower front part of comp0
sel = P[(P[:, 2] < -0.06) & (np.abs(P[:, 0]) < 0.25) & (P[:, 1] < 0.0)]
A = np.c_[2 * sel, np.ones(len(sel))]; b = (sel ** 2).sum(1)
x, *_ = np.linalg.lstsq(A, b, rcond=None); cen = x[:3]; r = np.sqrt(x[3] + cen @ cen)
d = np.linalg.norm(sel - cen, axis=1)
out('sac centre', cen.round(3), 'r', round(r, 3), 'resid p90', round(float(np.percentile(np.abs(d - r), 90)), 3), 'n', len(sel))
for z in np.arange(-0.05, 0.46, 0.03):
    s = P[np.abs(P[:, 2] - z) < 0.012]
    mid = s[np.abs(s[:, 0]) < 0.05]
    if len(mid):
        out(f'z {z:.2f} mid y {mid[:,1].min():.3f}..{mid[:,1].max():.3f} x {s[:,0].min():.3f}..{s[:,0].max():.3f} n {len(s)}')
for side in (1, -1):
    for z in np.arange(-0.12, 0.25, 0.03):
        s = P[(np.abs(P[:, 2] - z) < 0.012) & (side * P[:, 0] > 0.09) & (side * P[:, 0] < 0.26) & (P[:, 1] < 0.02)]
        if len(s):
            # nearest-to-body cluster: the arm is the frontmost thin part
            out(f'arm{side:+d} z {z:.2f} x {s[:,0].mean():.3f} ({s[:,0].min():.3f}..{s[:,0].max():.3f}) y {s[:,1].mean():.3f} ({s[:,1].min():.3f}..{s[:,1].max():.3f}) n {len(s)}')
for z in (0.08, 0.12, 0.16, 0.2, 0.24):
    for x0 in (0.04, 0.07, 0.1):
        s = P[(np.abs(P[:, 2] - z) < 0.015) & (np.abs(np.abs(P[:, 0]) - x0) < 0.015)]
        if len(s):
            out(f'back z {z} |x| {x0} y max {s[:,1].max():.3f} min {s[:,1].min():.3f}')
