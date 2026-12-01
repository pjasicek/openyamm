#!/usr/bin/env python3
"""Compare LOD0 geometry (every primitive's indices and vertex attributes) and clip/skin data of two GLBs.
python3 geo_same.py a.glb b.glb <node>"""
import sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__file__))
import bglbio as gb
a, b, node = sys.argv[1:4]
out = []
for path in (a, b):
    doc, binary = gb.read(path)
    nd = next(n for n in doc['nodes'] if n.get('name') == node and 'mesh' in n)
    out.append((doc, binary, gb.prims(doc, binary, nd['mesh'])))
for pa, pb in zip(out[0][2], out[1][2]):
    print(pa['material'], pb['material'], {k: (pa[k].shape == pb[k].shape and bool(np.array_equal(pa[k], pb[k]))) for k in pa if k != 'material'})
da, db = out[0][0], out[1][0]
print('anims', [x.get('name') for x in da.get('animations', [])] == [x.get('name') for x in db.get('animations', [])])
import json
for i, (x, y) in enumerate(zip(da['animations'], db['animations'])):
    ca = [gb.acc(da, out[0][1], s['input']).tobytes() + gb.acc(da, out[0][1], s['output']).tobytes() for s in x['samplers']]
    cb = [gb.acc(db, out[1][1], s['input']).tobytes() + gb.acc(db, out[1][1], s['output']).tobytes() for s in y['samplers']]
    if ca != cb:
        print('clip differs', x.get('name'))
print('nodes same', [n.get('name') for n in da['nodes']] == [n.get('name') for n in db['nodes']])
