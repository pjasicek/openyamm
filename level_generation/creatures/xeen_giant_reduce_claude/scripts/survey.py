#!/usr/bin/env python3
"""Where the LOD0 faces are: per connected piece and per dominant bone, faces and area. Usage: survey.py <glb> <node>"""
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb
doc, b = gb.read(sys.argv[1]); node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
joints = [doc['nodes'][j]['name'] for j in doc['skins'][node['skin']]['joints']]
for pr in gb.prims(doc, b, node['mesh']):
    P, T, J, W, UV = pr['POSITION'].astype(float), pr['T'], pr['JOINTS_0'], pr['WEIGHTS_0'].astype(float), pr['TEXCOORD_0']
    key = np.round(P, 6); _, wv = np.unique(key, axis=0, return_inverse=True); wv = wv.ravel(); FT = wv[T]; nW = wv.max() + 1
    r = np.r_[FT[:, 0], FT[:, 1], FT[:, 2]]; c = np.r_[FT[:, 1], FT[:, 2], FT[:, 0]]
    nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nW, nW)), directed=False); fl = lab[FT[:, 0]]
    area = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2
    print(pr['material'], 'faces', len(T), 'verts', len(P), 'topo verts', nW, 'pieces', nc, 'area m2', area.sum().round(3))
    print('bounds', P.min(0).round(3), P.max(0).round(3))
    cnt = np.bincount(fl); order = np.argsort(-cnt)
    print('largest pieces', [(int(cnt[i])) for i in order[:12]], 'pieces <=80 faces', int((cnt <= 80).sum()), 'faces in them', int(cnt[cnt <= 80].sum()))
    fw = np.zeros((len(T), len(joints)))
    for k in range(3):
        for q in range(J.shape[1]):
            np.add.at(fw, (np.arange(len(T)), J[T[:, k], q]), W[T[:, k], q])
    dom = fw.argmax(1)
    tab = {}
    for f, d in enumerate(dom):
        tab.setdefault(joints[d], [0, 0.0]); tab[joints[d]][0] += 1; tab[joints[d]][1] += area[f]
    for n, (k, a) in sorted(tab.items(), key=lambda kv: -kv[1][0]):
        print(f'  {n:28s} {k:6d} faces  {a*1e4:8.1f} cm2  {a/k*1e4 if k else 0:6.2f} cm2/face')
    u = UV[T].mean(1)
    print('UV u>0.5 faces', int((u[:, 0] > 0.5).sum()), 'u range', UV[:, 0].min(), UV[:, 0].max())
