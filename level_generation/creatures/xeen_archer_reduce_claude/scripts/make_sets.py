#!/usr/bin/env python3
"""Keep set and cut groups per LOD0 face of the archer body (one primitive Archer_A, merged atlas: body set at u < 0.49,
head set at u > 0.51). Writes work/glb_sets_<label>.npz (keep, group, lining, lined per face, mpqem.py's format) and
review/sets_<label>.png (classes from front, side, back, top).
Exact (keep): the face (head-set faces in front of the cranium box, with eyes, ears, jaw, chin and neck seam), the
neck seam (any face within 1 cm of the other texture set), fingers (finger-dominant faces), the grip contact (hand faces
within GRIP m of the posed bow or arrow at 10 Hz in every clip), the bowstring (Bow/StringNock), small pieces of up to
SMALL faces (16 quiver arrows, buckle), soles (all corners below SOLE m).
Groups: 1 cranium (head-set back/top: hair), 2 hand (palm and back of hand outside the grip), 3 boots above the soles,
0 the rest (torso shell with arms, capelet, jerkin, legs, quiver, strap, belt) at the ladder ratio.
Usage: make_sets.py <label>   (env GRIP 0.025, SOLE 0.03, SMALL 80, CRANIUM_Z 0.02, CRANIUM_Y 1.60, EAR_X 0.07)"""
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE / 'scripts'))
from glb_pose import Glb, Model  # noqa: E402
import bglbio as gb  # noqa: E402

label = sys.argv[1]
GRIP = float(os.environ.get('GRIP', '0.025')); SOLE = float(os.environ.get('SOLE', '0.03'))
SMALL = int(os.environ.get('SMALL', '80')); CZ = float(os.environ.get('CRANIUM_Z', '0.02'))
CY = float(os.environ.get('CRANIUM_Y', '1.60')); EARX = float(os.environ.get('EAR_X', '0.07'))
SRC = HERE / 'work/before/xeen_archer.glb'
doc, b = gb.read(SRC); node = next(n for n in doc['nodes'] if n.get('name') == 'Archer' and 'mesh' in n)
pr = gb.prims(doc, b, node['mesh'])[0]
T = pr['T']; P = pr['POSITION'].astype(float); UV = pr['TEXCOORD_0'].astype(float)
J = pr['JOINTS_0']; W = pr['WEIGHTS_0'].astype(float)
names = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
dom = J[np.arange(len(J)), W.argmax(1)]
fdom = np.array([Counter(dom[t]).most_common(1)[0][0] for t in T])
fname = np.array([names[d] for d in fdom])
C = P[T].mean(1)
headset = UV[T].mean(1)[:, 0] > 0.5
# pieces by position
key = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].reshape(-1); TF = key[T]; n = key.max() + 1
r = np.concatenate([TF[:, 0], TF[:, 1], TF[:, 2]]); c = np.concatenate([TF[:, 1], TF[:, 2], TF[:, 0]])
_, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
fl = lab[TF[:, 0]]; size = Counter(fl); fsize = np.array([size[x] for x in fl])

keep = np.zeros(len(T), bool); group = np.zeros(len(T), np.int64); why = np.full(len(T), '', object)
def mark(m, w):
    new = m & ~keep; keep[m] = True; why[new] = w; return int(new.sum())

cran = headset & (((C[:, 2] <= CZ) & (C[:, 1] >= CY) & (np.abs(C[:, 0]) < EARX)) | ((C[:, 1] > 1.77) & (C[:, 2] < 0.10)))
cran &= fsize > SMALL
face = headset & ~cran
log = {}
log['face'] = mark(face, 'face')
# seam between the sets: faces within 1 cm of a vertex of the other set
hv = np.unique(T[headset]); bv = np.unique(T[~headset])
dh, _ = cKDTree(P[hv]).query(C); db, _ = cKDTree(P[bv]).query(C)
log['set seam'] = mark((~headset & (dh < 0.01)) | (headset & (db < 0.01)), 'seam')
log['fingers'] = mark(np.char.find(fname.astype(str), 'Finger') >= 0, 'finger')
log['string'] = mark(np.isin(fname, ['Bow', 'StringNock']), 'string')
log['small'] = mark(fsize <= SMALL, 'small')
log['soles'] = mark((P[T][:, :, 1] < SOLE).all(1), 'sole')
# grip contact: bow and arrow attachments posed on their joints over every clip
g = Glb(str(SRC)); model = Model(g)
hand = np.isin(fname, ['B_L_Hand', 'B_R_Hand', 'B_L_ForearmTwist', 'B_R_ForearmTwist', 'B_L_Forearm', 'B_R_Forearm'])
hand_f = np.flatnonzero(hand & ~keep)
near = np.zeros(len(T), bool)
atts = {}
for stem, joint in (('xeen_archer_bow', 'Bow'), ('xeen_archer_arrow', 'Arrow')):
    d2, b2 = gb.read(HERE / f'work/before/{stem}.glb'); nd = next(x for x in d2['nodes'] if 'mesh' in x)
    atts[joint] = gb.prims(d2, b2, nd['mesh'])[0]['POSITION'].astype(float)
jidx = {j: next(i for i, x in enumerate(doc['nodes']) if x.get('name') == j) for j in atts}
for clip in model.clips:
    t1 = model.clip_times(clip)[-1]
    for t in np.append(np.arange(0, t1, 0.1), t1):
        world = model.world(model.sample(clip, t))
        posed = model.skinned_positions(world)[0][0]
        hc = posed[T[hand_f]].mean(1)
        for joint, V in atts.items():
            M = world[jidx[joint]]
            if abs(np.linalg.det(M[:3, :3])) < 1e-6:
                continue
            Vp = V @ M[:3, :3].T + M[:3, 3]
            d, _ = cKDTree(Vp).query(hc)
            near[hand_f[d < GRIP]] = True
log['grip'] = mark(near, 'grip')
group[headset & cran & ~keep] = 1
group[np.isin(fname, ['B_L_Hand', 'B_R_Hand']) & ~keep] = 2
boots = np.isin(fname, ['B_L_Foot', 'B_R_Foot', 'B_L_Toe0', 'B_R_Toe0']) & ~keep
group[boots] = 3
free = ~keep
print('SETS', label, 'faces', len(T), 'kept', int(keep.sum()), log)
print('GROUPS', {gl: int(((group == gl) & free).sum()) for gl in range(4)})
np.savez(HERE / f'work/glb_sets_{label}.npz', keep=keep, group=group, lining=np.zeros(len(T), bool),
         lined=np.zeros(len(T), bool), why=why.astype(str))
# picture: front (x,y), side (z,y), back (-x,y), top (x,z); kept grey-blue by reason, groups coloured
col = {'face': (90, 90, 200), 'seam': (40, 40, 120), 'finger': (200, 120, 200), 'string': (0, 0, 0), 'small': (120, 80, 40),
       'sole': (60, 60, 60), 'grip': (230, 30, 30)}
gcol = {0: (200, 200, 200), 1: (240, 200, 60), 2: (60, 200, 90), 3: (60, 200, 220)}
S = 500; im = Image.new('RGB', (S * 4, S), 'white'); d = ImageDraw.Draw(im)
views = [(lambda p: (p[..., 0], p[..., 1]), 0, 2), (lambda p: (p[..., 2], p[..., 1]), 1, 0), (lambda p: (-p[..., 0], p[..., 1]), 2, 2),
         (lambda p: (p[..., 0], -p[..., 2] * 1 + 0.9), 3, 1)]
for proj, k, depth_axis in views:
    x, y = proj(P[T]); dep = P[T][..., 2].mean(1) if k == 0 else (P[T][..., 0].mean(1) if k == 1 else (-P[T][..., 2].mean(1) if k == 2 else P[T][..., 1].mean(1)))
    order = np.argsort(dep)
    for f in order:
        cc = col[why[f]] if keep[f] else gcol[group[f]]
        pts = [(k * S + S / 2 + x[f, i] * S / 2.0, S - (y[f, i] - 0.0) * S / 1.9) for i in range(3)]
        d.polygon(pts, fill=cc, outline=tuple(int(v * 0.8) for v in cc))
im.save(HERE / f'review/sets_{label}.png')
# head close-up: same 4 views around the head
im = Image.new('RGB', (S * 4, S), 'white'); d = ImageDraw.Draw(im)
hf = np.flatnonzero(C[:, 1] > 1.45)
for proj, k, _ in views:
    x, y = proj(P[T]); dep = [P[T][..., 2], P[T][..., 0], -P[T][..., 2], P[T][..., 1]][k].mean(1)
    cy = 1.65 if k < 3 else 0.9 - 0.07
    for f in hf[np.argsort(dep[hf])]:
        cc = col[why[f]] if keep[f] else gcol[group[f]]
        pts = [(k * S + S / 2 + (x[f, i] - (0 if k != 1 else 0.07)) * S / 0.4, S / 2 - (y[f, i] - cy) * S / 0.4) for i in range(3)]
        d.polygon(pts, fill=cc, outline=tuple(int(v * 0.8) for v in cc))
im.save(HERE / f'review/sets_{label}_head.png')
