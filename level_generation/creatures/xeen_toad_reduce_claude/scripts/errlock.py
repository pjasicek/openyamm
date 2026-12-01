#!/usr/bin/env python3
"""One error-lock round (playbook: keep the source faces around a spot that fails, once): faces of the first primitive with
a corner within R m (rest) of a dropped vertex whose posed error (err_np.py ERR_DUMP) exceeded E mm join the keep set.
Usage: errlock.py <glb> <node> <sets_in.npz> <errdump.json> <sets_out.npz> [E_mm=5] [R=0.015]"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb  # noqa: E402
glb, node, sin, dump, sout = sys.argv[1:6]
E = float(sys.argv[6]) / 1000 if len(sys.argv) > 6 else 0.005; R = float(sys.argv[7]) if len(sys.argv) > 7 else 0.015
doc, b = gb.read(glb); nd = next(n for n in doc['nodes'] if n.get('name') == node and 'mesh' in n)
pr = gb.prims(doc, b, nd['mesh'])[0]; P = pr['POSITION'].astype(np.float64); T = pr['T']
s = dict(np.load(sin)); d = json.load(open(dump))
bad = [int(k) for k, (e, w) in d.items() if e > E]
print('vertices over', E * 1000, 'mm:', len(bad), sorted(((round(d[str(v)][0] * 1000, 1), d[str(v)][1]) for v in bad), reverse=True)[:10])
near = cKDTree(P[bad]).query(P[T].reshape(-1, 3))[0].reshape(-1, 3).min(1) < R if bad else np.zeros(len(T), bool)
keep = s['keep'].copy(); n0 = keep[:len(T)].sum(); keep[:len(T)] |= near
print('kept', int(n0), '->', int(keep[:len(T)].sum()))
s['keep'] = keep; np.savez(sout, **s)
