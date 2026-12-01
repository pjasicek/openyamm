#!/usr/bin/env python3
"""GLB versions of the toad's D-118 gates (repair_gates.py works on the project blend), every key time of every clip,
LOD0 of node Toad (Toad_A + Mouth) and the Tongue node:
  floor    lowest posed vertex (cm, model units are metres) of the body, and of the core (body piece, head, eyes)
  stretch  largest elongation of one hind-leg edge against its rest length (cm)
  area     largest posed/rest area ratio of one body face (a face that stretches into a spike)
  over     highest hind-leg vertex above the rest back top over the hips, in the Body bone's frame (cm; upright clips)
  tongue   how far tongue vertices reach outside... approximated as the tongue tip's distance in front of the lips (cm)
Usage: clip_gates_glb.py <glb> [mp.npz with the candidate's Toad_A faces, else the GLB's own] -> one line per clip"""
import json
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts')); sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
import bglbio as gb  # noqa: E402
from glb_pose import Glb, Model  # noqa: E402
glb = sys.argv[1]
doc, b = gb.read(glb)
ni = next(i for i, n in enumerate(doc['nodes']) if n.get('name') == 'Toad' and 'mesh' in n)
prims = gb.prims(doc, b, doc['nodes'][ni]['mesh'])
m = Model(Glb(glb)); mine = [k for k, e in enumerate(m.primitives) if e['node'] == ni]
a = np.load(HERE / 'work/analyze_Toad_A.npz')   # pieces of the installed LOD0 (same vertex buffer when given an mp.npz)
T = prims[0]['T']
if len(sys.argv) > 2 and sys.argv[2]:
    T = np.load(sys.argv[2])['Toad_A']
P = prims[0]['POSITION'].astype(np.float64)
src_doc, src_b = gb.read(HERE / 'work/before/xeen_toad.glb')
srcT = gb.prims(src_doc, src_b, src_doc['nodes'][23]['mesh'])[0]['T']
piece_v = np.full(len(P), -1); piece_v[srcT.ravel()] = np.repeat(a['piece'], 3)
hind = np.isin(piece_v, (7, 0)); core = np.isin(piece_v, (2, 5, 8, 4))
E = np.unique(np.sort(np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1), axis=0)
Eh = E[hind[E[:, 0]] & hind[E[:, 1]]]
rest_len = np.linalg.norm(P[Eh[:, 0]] - P[Eh[:, 1]], axis=1)
rest_area = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
jn = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
body = doc['skins'][0]['joints'][jn.index('Body')]
out = {}
for clip in m.clips:
    r = dict(floor=9e9, core=9e9, stretch=0.0, area=0.0, over=-9e9)
    for t in m.clip_times(clip):
        W = m.world(m.sample(clip, t)); sp = m.skinned_positions(W)
        X = sp[mine[0]][0]; used = np.unique(T)
        r['floor'] = min(r['floor'], X[used, 1].min() * 100, sp[mine[1]][0][:, 1].min() * 100)
        r['core'] = min(r['core'], X[np.intersect1d(used, np.flatnonzero(core)), 1].min() * 100)
        L = np.linalg.norm(X[Eh[:, 0]] - X[Eh[:, 1]], axis=1); r['stretch'] = max(r['stretch'], float((L - rest_len).max() * 100))
        A = np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=1)
        ok = rest_area > 1e-10; r['area'] = max(r['area'], float((A[ok] / rest_area[ok]).max()))
        if clip not in ('Death', 'Dead'):
            inv = np.linalg.inv(W[body]); B = X @ inv[:3, :3].T + inv[:3, 3]
            Brest = P @ np.linalg.inv(m.world({})[body])[:3, :3].T + np.linalg.inv(m.world({})[body])[:3, 3]
            back = Brest[np.intersect1d(used, np.flatnonzero(core)), 1].max()
            r['over'] = max(r['over'], float((B[np.intersect1d(used, np.flatnonzero(hind)), 1].max() - back) * 100))
    out[clip] = {k: round(v, 2) for k, v in r.items()}
    print(f"GATE {clip:9s} floor {out[clip]['floor']:7.2f} core {out[clip]['core']:7.2f} stretch {out[clip]['stretch']:6.2f} "
          f"area {out[clip]['area']:6.2f} over {out[clip]['over'] if out[clip]['over'] > -9e8 else '-'}")
if len(sys.argv) > 3:
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
