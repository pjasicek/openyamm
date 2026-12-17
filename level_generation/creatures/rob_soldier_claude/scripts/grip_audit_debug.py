#!/usr/bin/env python3
"""Debug one frame of the grip audit: shaft radius along the axis, per finger r-R spread and wrap at several
contact tolerances. Usage: grip_audit_debug.py <body glb> <prop glb> <clip> <t>"""
import sys

import numpy as np

import grip_audit_lib as G

rig = G.Rig(sys.argv[1], sys.argv[2])
o = G.metrics(rig, sys.argv[3], float(sys.argv[4]), np.array([0.0, 0.0, -1.0]))
F = o['_frame']
L = o['_L']
u, c0, R, e1, e2 = F['u'], F['c0'], F['R'], F['e1'], F['e2']
print('axis u (prop space)', np.round(u, 3), 'R mm', round(R * 1000, 1), 'nd.u', round(float(F['nd'] @ u), 3))
Q = rig.prop_pos
v = Q - c0
a = v @ u
r = np.linalg.norm(v - np.outer(a, u), axis=1)
skin = L[np.searchsorted(rig.sub, rig.skin_ids)]
ak = (skin - c0) @ u
print('hand axial span mm', round(ak.min() * 1000), round(ak.max() * 1000))
for z in np.arange(ak.min() - 0.03, ak.max() + 0.03, 0.01):
    k = (a >= z) & (a < z + 0.01) & (r < 0.05)
    if k.any():
        print(f'  shaft a={z * 1000:6.0f} mm: n {k.sum():3d} r min {r[k].min() * 1000:5.1f} med {np.median(r[k]) * 1000:5.1f} max {r[k].max() * 1000:5.1f}')
for f in G.FINGERS + ('Thumb',):
    P = L[np.searchsorted(rig.sub, rig.parts[f])]
    vv = P - c0
    aa = vv @ u
    pr = vv - np.outer(aa, u)
    rr = np.linalg.norm(pr, axis=1)
    ang = np.degrees(np.arctan2(pr @ e2, pr @ e1))
    spans = {tol: G.circ_span(ang[(rr - R) * 1000 <= tol]) for tol in (5, 10, 15, 25, 40)}
    print(f'{f:6s} r-R mm p5 {np.percentile(rr - R, 5) * 1000:5.1f} p50 {np.percentile(rr - R, 50) * 1000:5.1f}'
          f' axial {aa.min() * 1000:5.0f}..{aa.max() * 1000:5.0f}  ang {ang.min():5.0f}..{ang.max():5.0f}  spans {spans}')
    # angle histogram of its near verts (30 deg bins)
    k = (rr - R) * 1000 <= 25
    h = np.histogram(np.mod(ang[k], 360), bins=12, range=(0, 360))[0]
    print('        near-vert angle histogram 30-deg bins from palm dir:', h.tolist())
print('channel', round(o['channel_mm'], 1), 'r', round(o['channel_r_mm'], 1))
