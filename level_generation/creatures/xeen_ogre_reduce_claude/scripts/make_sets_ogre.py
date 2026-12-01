#!/usr/bin/env python3
"""Ogre keep set and groups on the installed GLB's LOD0 faces -> work/glb_sets_<tag>.npz for mpqem.py.
Kept exactly: the face of the head shell (every head-shell face in front of the FACE_Z plane and below FACE_Y: eyes,
lids, brows, nose, the cheek-to-cheek grin with lips, jaw, chin), every small piece (eyes, teeth: <= SMALL faces), the
fingers with their claws (any finger-dominant corner), the claws and toe claws (region mask B), the soles (faces within
SOLE m of the floor) and the neck seam (head-shell faces within NECK m of the tunic).
Groups (ratios in MP_GROUPS): 0 = arms and anything else (ladder ratio), 1 = hand palms and backs, 2 = cranium (back
and top of the bald head), 3 = fur tunic, 4 = bare legs and frog feet.
Usage: make_sets_ogre.py <tag>  (env SMALL=160 SOLE=0.02 FACE_Z=0.12 FACE_Y=1.72 NECK=0.015)"""
import os
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).parent))
import common_sets as C  # noqa: E402
HERE = Path(__file__).resolve().parents[1]
tag = sys.argv[1]
E = lambda k, d: float(os.environ.get(k, d))
SMALL = int(E('SMALL', 160)); SOLE = E('SOLE', 0.02); FACE_Z = E('FACE_Z', 0.12); FACE_Y = E('FACE_Y', 1.72); NECK = E('NECK', 0.015)
doc, pr = C.load(HERE / 'work/before/xeen_ogre.glb', 'Ogre')
P, T, UV = pr['POSITION'].astype(float), pr['T'], pr['TEXCOORD_0'].astype(float)
nf = len(T); piece = pr['piece']; sizes = C.piece_sizes(pr)
head_set = UV[T].mean(1)[:, 0] >= 0.5
small = np.array([sizes[p] <= SMALL for p in piece])
big = [p for p, n in sizes.items() if n > SMALL]
head = np.isin(piece, [p for p in big if head_set[piece == p].mean() > 0.9])
mask = np.asarray(Image.open(HERE / 'work' / 'tex_Ogre_A_B.png'), np.float32)
H, W = mask.shape[:2]
uvc = UV[T].mean(1); claw_f = mask[np.clip((uvc[:, 1] * H).astype(int), 0, H - 1), np.clip((uvc[:, 0] * W).astype(int), 0, W - 1), 2] > 127
# claws: faces with any corner on the claw region (sampled per corner too)
cu = UV[T].reshape(-1, 2); claw_c = (mask[np.clip((cu[:, 1] * H).astype(int), 0, H - 1), np.clip((cu[:, 0] * W).astype(int), 0, W - 1), 2] > 127).reshape(-1, 3)
claws = claw_f | claw_c.any(1)
fur = mask[np.clip((uvc[:, 1] * H).astype(int), 0, H - 1), np.clip((uvc[:, 0] * W).astype(int), 0, W - 1), 0] > 127
dom = pr['dom']
fing_v = np.array(['Finger' in d for d in dom]); hand_v = np.array([d.endswith('_Hand') for d in dom])
fingers = fing_v[T].any(1); palms = hand_v[T].any(1) & ~fingers
soles = (P[T][..., 1] < P[:, 1].min() + SOLE).all(1)
cen = P[T].mean(1)
face = head & (cen[:, 2] > FACE_Z) & (cen[:, 1] < FACE_Y)
tunic_piece = max((p for p in big if not head[piece == p].any()), key=lambda p: fur[piece == p].mean())
tunic = piece == tunic_piece
tree = cKDTree(P[np.unique(T[tunic])])
neck = head & (tree.query(P[T].reshape(-1, 3))[0].reshape(-1, 3).min(1) < NECK)
legs = (cen[:, 1] < 0.85) & ~head & ~tunic & ~fingers & ~palms
# ears (small, on the sides of the bald head; the head is turned a little towards +x): around each estimate the head
# vertices farthest from the head's vertical axis are the ear; head faces within EAR m of that ear centre are kept
hv = np.unique(T[head]); hc = P[hv].mean(0); ears = np.zeros(nf, bool); EAR = E('EAR', 0.05)
for est in ((-0.21, 1.64, 0.15), (0.29, 1.64, 0.01)):
    near = hv[np.linalg.norm(P[hv] - est, axis=1) < 0.07]
    r = np.linalg.norm((P[near] - hc)[:, [0, 2]], axis=1); ec = P[near[np.argsort(-r)[:30]]].mean(0)
    ears |= head & (np.linalg.norm(cen - ec, axis=1) < EAR)
    print('EAR centre', ec.round(3))
keep = face | small | fingers | claws | soles | neck | ears
group = np.zeros(nf, np.int64)
group[palms] = 1; group[head & ~face] = 2; group[tunic] = 3; group[legs] = 4
group[keep] = 0
np.savez(HERE / 'work' / f'glb_sets_{tag}.npz', keep=keep, group=group, lining=np.zeros(nf, bool), lined=np.zeros(nf, bool),
         pair=-np.ones(nf, np.int64))
free = ~keep
print('SETS', tag, 'faces', nf, 'keep', int(keep.sum()), f'({keep.mean() * 100:.1f} %)', 'face', int(face.sum()), 'head', int(head.sum()),
      'small', int(small.sum()), 'fingers', int(fingers.sum()), 'claws', int(claws.sum()), 'soles', int(soles.sum()), 'neck', int(neck.sum()), 'ears', int(ears.sum()),
      'tunic', int(tunic.sum()), 'free by group', {g: int((free & (group == g)).sum()) for g in range(5)})
