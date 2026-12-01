#!/usr/bin/env python3
"""Giant LOD0: faces per class (head set / body set, main shell / small pieces, hands, head region by height)."""
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb
doc, b = gb.read(sys.argv[1]); node = next(n for n in doc['nodes'] if n.get('name') == 'Giant' and 'mesh' in n)
joints = [doc['nodes'][j]['name'] for j in doc['skins'][node['skin']]['joints']]
pr = gb.prims(doc, b, node['mesh'])[0]
P, T, J, W, UV = pr['POSITION'].astype(float), pr['T'], pr['JOINTS_0'], pr['WEIGHTS_0'].astype(float), pr['TEXCOORD_0']
key = np.round(P, 6); _, wv = np.unique(key, axis=0, return_inverse=True); wv = wv.ravel(); FT = wv[T]; nW = wv.max() + 1
r = np.r_[FT[:, 0], FT[:, 1], FT[:, 2]]; c = np.r_[FT[:, 1], FT[:, 2], FT[:, 0]]
nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nW, nW)), directed=False); fl = lab[FT[:, 0]]
cnt = np.bincount(fl); main = fl == cnt.argmax()
headset = UV[T].mean(1)[:, 0] > 0.5
fw = np.zeros((len(T), len(joints)))
for k in range(3):
    for q in range(4):
        np.add.at(fw, (np.arange(len(T)), J[T[:, k], q]), W[T[:, k], q])
fw /= 3
hand = fw[:, [i for i, n in enumerate(joints) if 'Hand' in n or 'Finger' in n]].sum(1) > 0.5
cen = P[T].mean(1)
print('head set', headset.sum(), 'main', (headset & main).sum(), 'pieces', (headset & ~main).sum())
print('body set', (~headset).sum(), 'main', (~headset & main).sum(), 'pieces', (~headset & ~main).sum())
print('hands (main)', (hand & main).sum(), 'hands pieces', (hand & ~main).sum())
# pieces summary: by set and by height
for s, name in ((headset, 'head'), (~headset, 'body')):
    ids = np.unique(fl[s & ~main])
    sizes = cnt[ids]; ys = np.array([cen[fl == i][:, 1].mean() for i in ids])
    print(name, 'pieces', len(ids), 'sizes hist', np.histogram(sizes, [0, 4, 8, 16, 32, 64, 128, 400])[0].tolist(), 'y mean range', ys.min().round(2), ys.max().round(2))
    for i in ids[np.argsort(-sizes)][:8]:
        m = fl == i; print('   piece', i, cnt[i], 'centroid', cen[m].mean(0).round(3), 'dom', joints[fw[m].sum(0).argmax()])
# head shell by height / z
hm = headset & main
print('head shell y hist', np.histogram(cen[hm][:, 1], [1.3, 1.5, 1.6, 1.7, 1.8, 1.9, 2.01])[0].tolist())
print('head shell z (front +?) hist', np.histogram(cen[hm][:, 2], 8)[0].tolist(), np.histogram(cen[hm][:, 2], 8)[1].round(2).tolist())
bm = ~headset & main & ~hand
print('body shell (no hands)', bm.sum(), 'y hist', np.histogram(cen[bm][:, 1], [0, 0.1, 0.3, 0.6, 0.9, 1.2, 1.5, 2.01])[0].tolist())
