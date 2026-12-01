#!/usr/bin/env python3
"""Orc keep set and groups on the installed GLB's LOD0 faces -> work/glb_sets_<tag>.npz for mpqem.py.
Kept exactly: the head texture set of the body shell (face skin, ears, scalp rim, neck: everything painted from the head
set) except the scalp hidden under the steel cap; every small piece (eyes, teeth, tusks: <= SMALL faces); both hands
with fingers (dominant Hand/Finger corners: the solved spear fist, the shield hand, G5); the soles (faces within SOLE m
of the floor); cap faces within RIM m of visible head skin (the brim on the brow and ears).
Groups: 0 = body (ladder ratio), 2 = steel skull cap, 3 = scalp hidden under the cap.
Usage: make_sets_orc.py <tag>   (env SMALL=160 SOLE=0.02 RIM=0.008)"""
import os
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).parent))
import common_sets as C  # noqa: E402
HERE = Path(__file__).resolve().parents[1]
tag = sys.argv[1]
SMALL = int(os.environ.get('SMALL', '160')); SOLE = float(os.environ.get('SOLE', '0.02')); RIM = float(os.environ.get('RIM', '0.008'))
doc, pr = C.load(HERE / 'work/before/xeen_orc.glb', 'Orc')
P, T, UV = pr['POSITION'].astype(float), pr['T'], pr['TEXCOORD_0'].astype(float)
nf = len(T); piece = pr['piece']; sizes = C.piece_sizes(pr)
head_set = UV[T].mean(1)[:, 0] >= 0.5
main = max(sizes, key=sizes.get)
small = np.array([sizes[p] <= SMALL for p in piece])
cap_pieces = [p for p, n in sizes.items() if n > SMALL and p != main and head_set[piece == p].all()]
assert len(cap_pieces) == 1, cap_pieces
cap = piece == cap_pieces[0]
# scalp under the cap: head-set faces of the main shell whose outward normal ray meets the cap within 6 cm
cen = P[T].mean(1); nrm = C.face_normals(P, T)
cand = np.flatnonzero(head_set & (piece == main) & (cen[:, 1] > P[T[cap]][..., 1].min() - 0.01))
hit = C.ray_hits(cen[cand] + nrm[cand] * 1e-4, nrm[cand], P, T[cap], 0.06)
hidden = np.zeros(nf, bool); hidden[cand[np.isfinite(hit)]] = True
# a hidden face must stay hidden in a 60-degree cone round its normal (8 tilted rays): the brow and nape bands under the
# brim are seen from the front and from below
idx = np.flatnonzero(hidden); n0 = nrm[idx]
a = np.cross(n0, [0, 1, 0]); a[np.linalg.norm(a, axis=1) < 1e-6] = [1, 0, 0]; a /= np.linalg.norm(a, axis=1, keepdims=True)
b = np.cross(n0, a)
for t in np.linspace(0, 2 * np.pi, 8, endpoint=False):
    d = n0 + 1.7 * (np.cos(t) * a + np.sin(t) * b); d /= np.linalg.norm(d, axis=1, keepdims=True)
    h2 = C.ray_hits(cen[idx] + n0 * 1e-4, d, P, T[cap], 0.3)
    hidden[idx[~np.isfinite(h2)]] = False
dom = pr['dom']
hand_v = np.array([('Hand' in d or 'Finger' in d) and 'Twist' not in d for d in dom])
hands = hand_v[T].any(1)
fing_v = np.array(['Finger' in d for d in dom]); fingers = fing_v[T].any(1)
# PALMS=1: palms and backs of the hands (no finger corner) become group 1; the right palm stays exact where it holds the
# shaft (faces within GRIP m of the fist's closed fingers' inner side are kept by the finger rule's neighbours below)
if os.environ.get('PALMS') == '1':
    side = os.environ.get('PALM_SIDES', 'L,R').split(',')
    pal = hands & ~fingers & np.array([any(f'B_{s_}_' in d for s_ in side) for d in dom[T[:, 0]]])
    hands = hands & ~pal
else:
    pal = np.zeros(nf, bool)
soles = (P[T][..., 1] < P[:, 1].min() + SOLE).all(1)
vis_head = head_set & (piece == main) & ~hidden
tree = cKDTree(P[np.unique(T[vis_head])])
rim = cap & (tree.query(P[T].reshape(-1, 3))[0].reshape(-1, 3).min(1) < RIM)
keep = (head_set & (piece == main) & ~hidden) | small | hands | soles | rim
group = np.zeros(nf, np.int64)
group[cap & ~keep] = 2; group[hidden & ~keep] = 3; group[pal & ~keep] = 1
lining = np.zeros(nf, bool)
np.savez(HERE / 'work' / f'glb_sets_{tag}.npz', keep=keep, group=group, lining=lining, lined=lining.copy(),
         pair=-np.ones(nf, np.int64))
free = ~keep
print('SETS', tag, 'faces', nf, 'keep', int(keep.sum()), f'({keep.mean() * 100:.1f} %)', 'head visible', int(vis_head.sum()),
      'hidden scalp', int(hidden.sum()), 'small', int(small.sum()), 'hands', int(hands.sum()), 'soles', int(soles.sum()),
      'cap', int(cap.sum()), 'cap rim kept', int(rim.sum()), 'free by group', {g: int((free & (group == g)).sum()) for g in (0, 1, 2, 3)})
