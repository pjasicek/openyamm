"""Weights of the vertices inside a box of the mesh frame. Usage: weights_probe.py <npz> <zmin> <zmax> [xmin xmax]"""
import sys
import numpy as np

d = np.load(sys.argv[1]); co = d['co']; W = d['W']; names = list(d['names'])
zmin, zmax = float(sys.argv[2]), float(sys.argv[3])
sel = (co[:, 2] >= zmin) & (co[:, 2] <= zmax)
if len(sys.argv) > 5:
    sel &= (co[:, 0] >= float(sys.argv[4])) & (co[:, 0] <= float(sys.argv[5]))
idx = np.nonzero(sel)[0]
print(len(idx), 'vertices')
agg = {}
for i in idx:
    top = np.argsort(-W[i])[:3]
    key = tuple((names[j], round(float(W[i, j]), 2)) for j in top if W[i, j] > 0.05)
    agg[tuple(k[0] for k in key)] = agg.get(tuple(k[0] for k in key), 0) + 1
for k, v in sorted(agg.items(), key=lambda t: -t[1]):
    print(v, k)
