#!/usr/bin/env python3
"""Per-face regions of the Cerberus source (work/mesh_in.npz order) -> work/regions.npz.
side: 0 centre/body, 1 left head chain (_L), 2 right (_R); kind: shell (head/jaw surface of the main pieces),
teeth (small separate head/jaw pieces), eye (the two 92-96-face head pieces), tongue (the 210-face jaw piece),
maw (MawGlow material), neck, paw, leg, torso, tail."""
import collections
import numpy as np
m = np.load('work/mesh_in.npz'); fi = np.load('work/faces_info.npz'); piece = np.load('work/face_piece.npy')
f = m['faces']; dom = fi['dom'].astype(str); mat = (m['wuv'].reshape(-1, 3, 2)[:, 0, 0] // 2).astype(int)
size = collections.Counter(piece.tolist())
psize = np.array([size[p] for p in piece])
base = np.array([d[:-2] if d.endswith(('_L', '_R')) and d[:-2] in ('Head', 'Jaw', 'MawGlow', 'Socket_Bite', 'Neck1') else d for d in dom])
side = np.array([1 if d.endswith('_L') and b != d else 2 if d.endswith('_R') and b != d else 0 for d, b in zip(dom, base)])
# side neck copies whose dominant bone is the body (Spine3): their piece is a side head piece
pside = {}
for p in size:
    s = collections.Counter(side[piece == p].tolist()).most_common(1)[0][0]
    pside[p] = s
side = np.array([pside[p] for p in piece])
kind = np.full(len(f), 'torso', dtype='<U8')
headish = np.isin(base, ['Head', 'Jaw', 'Socket_Bite'])
kind[np.isin(base, ['Neck1'])] = 'neck'
kind[side > 0] = 'neck'                         # side pieces: everything not head-dominated is the sunk neck
kind[headish & (psize >= 2000)] = 'shell'
kind[headish & (psize < 2000) & (psize > 150)] = 'tongue'
kind[headish & (psize >= 90) & (psize <= 100)] = 'eye'
kind[headish & (psize < 90)] = 'teeth'
kind[mat == 1] = 'maw'
kind[np.char.find(base, 'Paw') >= 0] = 'paw'
kind[np.isin(base, ['UpperArm_L', 'UpperArm_R', 'ForeArm_L', 'ForeArm_R', 'Thigh_L', 'Thigh_R', 'Shin_L', 'Shin_R'])] = 'leg'
kind[np.char.startswith(base, 'Tail')] = 'tail'
np.savez('work/regions.npz', side=side, kind=kind, dom=dom)
tab = collections.Counter(zip(side.tolist(), kind.tolist()))
for k in sorted(tab):
    print(k, tab[k])
print('kinds', collections.Counter(kind.tolist()))
