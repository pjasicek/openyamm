#!/usr/bin/env python3
"""Keep / group sets per installed LOD0 face of the toad (primitives Toad_A, Mouth) for mpqem.py -> work/glb_sets_<tag>.npz.
Pieces from analyze.py (ids of the installed GLB: 2 body, 6/1 forelegs L/R, 7/0 hind legs L/R, 5/8 eye domes, 4 brow gland,
3/9 upper-arm lobes). The Mouth primitive is kept whole (mpqem MP_KEPT_PRIMS=Mouth); the Tongue node is not touched.
Kept exactly (brief: the tongue and its mouth exactly; the face stays exact):
- eye domes, brow gland and every piece of up to SMALL faces;
- lips: Toad_A faces with any Jaw weight, and faces within LIP m of a Mouth vertex (the lip crease and both lips);
- snout: Head-dominated body faces in front of SNOUT_Z (m, +z forward) and above the lip line (nostrils, the face front);
- soles: faces with every corner below SOLE m (the sitting contact: belly, palms, feet).
Groups (MP_GROUPS): 0 body (back, flanks, belly; the ladder ratio), 1 foreleg arms (UpperArm/ForeArm), 2 forefeet (Hand),
3 hind legs (Thigh/Shin/Foot), 4 hind toes (Toes), 5 the rest of the head, 6 throat.
EYELID > 0: lids and brows (body faces within EYELID m of an eye dome or the gland) kept too.
Usage: make_sets_toad.py <tag>   (env SMALL LIP SNOUT_Z SOLE EYELID); EXTRA_SETS=<sets.npz>: OR its keep (an error lock)"""
import os
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
import bglbio as gb  # noqa: E402
tag = sys.argv[1]
E = lambda k, d: float(os.environ.get(k, d))
SMALL, LIP, SNOUT_Z, SOLE = E('SMALL', '80'), E('LIP', '0.025'), E('SNOUT_Z', '0.74'), E('SOLE', '0.01')
doc, b = gb.read(HERE / 'work/before/xeen_toad.glb')
nd = next(n for n in doc['nodes'] if n.get('name') == 'Toad' and 'mesh' in n)
prs = gb.prims(doc, b, nd['mesh']); pr, mo = prs[0], prs[1]
assert pr['material'] == 'Toad_A' and mo['material'] == 'Mouth'
jn = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
P = pr['POSITION'].astype(np.float64); T = pr['T']; c = P[T].mean(1); nf = len(T)
J = pr['JOINTS_0']; W = pr['WEIGHTS_0'].astype(np.float64)
a = np.load(HERE / 'work/analyze_Toad_A.npz'); piece, domf = a['piece'], a['domf']
size = Counter(piece.tolist()); psize = np.array([size[p] for p in piece])
dname = np.array([jn[j] for j in domf])
BODY, FORE, HIND, EYES, GLAND = 2, (6, 1), (7, 0), (5, 8), 4
rep = {}
small = np.isin(piece, (*EYES, GLAND)) | (psize <= SMALL); rep['eyes, gland, small pieces'] = int(small.sum())
jaw = jn.index('Jaw')
jawv = ((J == jaw) & (W > 0)).any(1)
lips = jawv[T].any(1) | (cKDTree(mo['POSITION'].astype(np.float64)).query(P[T].reshape(-1, 3))[0].reshape(-1, 3).min(1) < LIP)
rep['lips'] = int((lips & ~small).sum())
lipy = mo['POSITION'][:, 1].min()
snout = (piece == BODY) & (dname == 'Head') & (c[:, 2] > SNOUT_Z) & (c[:, 1] > lipy); rep['snout'] = int((snout & ~small & ~lips).sum())
# lids and brows (EYELID m, default 0: off): body faces with a corner within EYELID of an eye dome or the brow gland
EYELID = E('EYELID', '0')
lids = np.zeros(nf, bool)
if EYELID > 0:
    eyev = P[np.unique(T[np.isin(piece, (*EYES, GLAND))])]
    lids = (piece == BODY) & (cKDTree(eyev).query(P[T].reshape(-1, 3))[0].reshape(-1, 3).min(1) < EYELID)
    # the right dorsolateral ridge is part of the body shell (the left one is the separate gland piece): keep the body
    # faces within RIDGE m of the gland mirrored to +x
    gv = P[np.unique(T[piece == GLAND])] * [-1, 1, 1]
    lids |= (piece == BODY) & (cKDTree(gv).query(P[T].reshape(-1, 3))[0].reshape(-1, 3).min(1) < E('RIDGE', '0.015'))
rep['lids, brows, right ridge'] = int((lids & ~small & ~lips & ~snout).sum())
snout |= lids
sole = P[T][:, :, 1].max(1) < SOLE; rep['soles'] = int((sole & ~small & ~lips & ~snout).sum())
keep = small | lips | snout | sole
group = np.zeros(nf, np.int64)
isf = np.isin(piece, FORE); ish = np.isin(piece, HIND)
group[isf] = 1; group[isf & np.char.startswith(dname, 'Hand')] = 2
group[ish] = 3; group[ish & np.char.startswith(dname, 'Toes')] = 4
group[(piece == BODY) & (dname == 'Head')] = 5
group[(piece == BODY) & (dname == 'Throat')] = 6
rep['kept total'] = int(keep.sum())
for gl in range(7):
    rep[f'group {gl} free'] = int(((group == gl) & ~keep).sum())
for k, v in rep.items():
    print(f'{k:28s} {v}')
if os.environ.get('EXTRA_SETS'):
    ex = np.load(os.environ['EXTRA_SETS'])['keep'][:nf]; rep['extra (error lock)'] = int((ex & ~keep).sum()); keep |= ex
    rep['kept total'] = int(keep.sum())
mk = np.ones(len(mo['T']), bool)
np.savez(HERE / 'work' / f'glb_sets_{tag}.npz', keep=np.r_[keep, mk], group=np.r_[group, np.zeros(len(mk), np.int64)])
lab = np.where(keep, 1, 2 + group); lab[lips | snout] = 9
np.save(HERE / 'work' / f'lab_sets_{tag}.npy', np.r_[lab, np.full(len(mk), 9)])
