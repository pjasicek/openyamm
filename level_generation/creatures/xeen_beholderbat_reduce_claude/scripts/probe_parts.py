#!/usr/bin/env python3
"""Probe: per piece size/dominant bone/centroid; big-eye mask channels by angle from the pupil axis; cap faces by radius."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb
from cfg import SRC, NODE, HERE
doc, b = gb.read(SRC); node = next(n for n in doc['nodes'] if n.get('name') == NODE and 'mesh' in n)
joints = [doc['nodes'][j]['name'] for j in doc['skins'][node['skin']]['joints']]
pr = gb.prims(doc, b, node['mesh'])[0]
P, T, J, W, UV = pr['POSITION'].astype(float), pr['T'], pr['JOINTS_0'], pr['WEIGHTS_0'].astype(float), pr['TEXCOORD_0']
key = np.round(P, 6); _, wv = np.unique(key, axis=0, return_inverse=True); wv = wv.ravel(); FT = wv[T]; nW = wv.max() + 1
r = np.r_[FT[:, 0], FT[:, 1], FT[:, 2]]; c = np.r_[FT[:, 1], FT[:, 2], FT[:, 0]]
nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nW, nW)), directed=False); fl = lab[FT[:, 0]]
cnt = np.bincount(fl)
fw = np.zeros((len(T), len(joints)))
for k in range(3):
    for q in range(4):
        np.add.at(fw, (np.arange(len(T)), J[T[:, k], q]), W[T[:, k], q])
cen = P[T].mean(1)
for i in np.argsort(-cnt):
    m = fl == i; s = fw[m].sum(0) / m.sum()
    top = np.argsort(-s)[:3]
    print('piece', i, cnt[i], 'centroid', cen[m].mean(0).round(3), 'bones', [(joints[t], round(float(s[t]), 2)) for t in top], 'bbox', (P[T[m]].reshape(-1,3).max(0)-P[T[m]].reshape(-1,3).min(0)).round(3))
mask = np.asarray(Image.open(HERE / 'work' / 'tex_Beholderbat_A_A.png').convert('RGBA'), np.float32)
base = np.asarray(Image.open(HERE / 'work' / 'tex_Beholderbat_A_B.png').convert('RGB'), np.float32)
def samp(im, uv):
    H, Wd = im.shape[:2]; x = np.clip((uv[:, 0] % 1) * Wd, 0, Wd - 1).astype(int); y = np.clip((uv[:, 1] % 1) * H, 0, H - 1).astype(int); return im[y, x]
eye = fl == np.argmax([cnt[i] if fw[fl == i].sum(0)[joints.index('Eye')] > 0.5 * (fl == i).sum() else 0 for i in range(nc)])
C0 = np.array([0, 0.19, 0]); ax = np.array([0, 0, 1.0])
v = cen[eye] - C0; ang = np.degrees(np.arccos(np.clip((v / np.linalg.norm(v, axis=1, keepdims=True)) @ ax, -1, 1)))
uvc = UV[T[eye]].mean(1); mk = samp(mask, uvc); bc = samp(base, uvc)
for a0 in range(0, 60, 2):
    s = (ang >= a0) & (ang < a0 + 2)
    if s.any():
        print(f'eye angle {a0:3d}-{a0+2:3d}: faces {int(s.sum()):4d} mask RGBA {mk[s].mean(0).round(0)} base {bc[s].mean(0).round(0)}')
print('eye faces by angle 10deg', np.histogram(ang, np.arange(0, 190, 10))[0].tolist())
