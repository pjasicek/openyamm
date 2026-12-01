#!/usr/bin/env python3
"""Keep / group sets per installed LOD0 face of the witch (one primitive, Witch_A) for mpqem.py -> work/glb_sets_<tag>.npz.
Pieces from analyze.py (connected by welded position; ids of the installed GLB: 3 the torso+head+robe shell, 32 the horned
mask, 43 the jaw/collar frame, 10 the legs, 114/4 the boots, 122/0 the gloved hands, 115/2 the arms, 41 the front panel).
Kept exactly (brief: the face stays exact; fingers, grips, soles, small pieces):
- face: shell faces above FACE_Y and in front of FACE_Z (nose, lips, mouth, cheeks, chin, the throat under the chin);
- the mask, the jaw frame, every piece of up to SMALL faces (mane cards, eyes, fangs, beads, wrist studs, boot spikes,
  tatters: their ends taper into points at any cut);
- neck seam: shell faces within NECK m of the jaw frame;
- hands: hand-piece faces dominated by the hand or a finger joint (the staff grip and every finger);
- soles: boot faces with every corner below SOLE m;
- contact: faces whose posed centroid comes within CONTACT m of a posed hand vertex or of the staff (attached on the
  Staff joint) in any sampled frame (10 Hz, every clip): G6's elbow/forearm/staff contacts keep their surface.
Groups (mpqem MP_GROUPS): 0 shell below the neck (robe, bodice, sleeves; the ladder ratio), 1 legs (under the robe),
2 boots, 3 the rest of the head shell and mane pieces over SMALL faces, 4 glove cuffs, 5 arms, 6 front panel.
Usage: make_sets_witch.py <tag>   (env FACE_Y FACE_Z SMALL NECK SOLE CONTACT)"""
import os
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts')); sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
import bglbio as gb  # noqa: E402
from glb_pose import Glb, Model  # noqa: E402
tag = sys.argv[1]
E = lambda k, d: float(os.environ.get(k, d))
FACE_Y, FACE_Z, SMALL, NECK = E('FACE_Y', '1.45'), E('FACE_Z', '0.15'), E('SMALL', '80'), E('NECK', '0.015')
SOLE, CONTACT = E('SOLE', '0.012'), E('CONTACT', '0.025')
glb = HERE / 'work/before/xeen_witch.glb'
doc, b = gb.read(glb)
ni = next(i for i, n in enumerate(doc['nodes']) if n.get('name') == 'Witch' and 'mesh' in n)
pr = gb.prims(doc, b, doc['nodes'][ni]['mesh'])[0]
P = pr['POSITION'].astype(np.float64); T = pr['T']; c = P[T].mean(1); nf = len(T)
jn = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
a = np.load(HERE / 'work/analyze_Witch_A.npz'); piece, domf = a['piece'], a['domf']
size = Counter(piece.tolist()); psize = np.array([size[p] for p in piece])
MAIN, MASK, JAW, LEGS, BOOTS, HANDS, ARMS, PANEL = 3, 32, 43, 10, (114, 4), (122, 0), (115, 2), 41
dname = np.array([jn[j] for j in domf])
rep = {}
face = (piece == MAIN) & (c[:, 1] > FACE_Y) & (c[:, 2] > FACE_Z); rep['face'] = int(face.sum())
frame = np.isin(piece, (MASK, JAW)); rep['mask + jaw frame'] = int(frame.sum())
small = psize <= SMALL; rep['small pieces'] = int((small & ~face & ~frame).sum())
jawv = P[np.unique(T[piece == JAW])]
neck = (piece == MAIN) & (cKDTree(jawv).query(P[T].reshape(-1, 3))[0].reshape(-1, 3).min(1) < NECK); rep['neck seam'] = int((neck & ~face).sum())
onhand = np.isin(piece, HANDS)
hand = onhand & np.array([('Hand' in n) or ('Finger' in n) for n in dname]); rep['hands, fingers'] = int(hand.sum())
sole = np.isin(piece, BOOTS) & (P[T][:, :, 1].max(1) < SOLE); rep['soles'] = int(sole.sum())
# contact over every clip at 10 Hz
g = Glb(str(glb)); model = Model(g)
mine = [k for k, e in enumerate(model.primitives) if e['node'] == ni]
sd, sb = gb.read(HERE / 'work/before/xeen_witch_staff.glb'); spr = gb.prims(sd, sb, 0)[0]
# the staff surface sampled about every 1 cm (the shaft has long faces with no vertex inside the fist)
_sp, _st = spr['POSITION'].astype(np.float64), spr['T']; samples = []
for t in _st:
    a_, b_, c_ = _sp[t]; k = int(np.clip(max(np.linalg.norm(b_ - a_), np.linalg.norm(c_ - a_), np.linalg.norm(c_ - b_)) / 0.01, 1, 200))
    i_, j_ = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); m_ = i_ + j_ <= k
    w_ = np.stack([i_[m_], j_[m_], k - i_[m_] - j_[m_]], 1) / k; samples.append(w_ @ _sp[t])
sp = np.unique(np.round(np.vstack(samples), 4), axis=0); sp = np.c_[sp, np.ones(len(sp))]
staff_node = [n.get('name') for n in doc['nodes']].index('Staff')
handv = np.unique(T[onhand])
contact = np.zeros(nf, bool); frames = 0
for clip in model.clips:
    t1 = model.clip_times(clip)[-1]
    for t in np.append(np.arange(0, t1, 0.1), t1):
        W = model.world(model.sample(clip, t))
        X = model.skinned_positions(W)[mine[0]][0]
        st = (sp @ W[staff_node].T)[:, :3]
        pts = np.vstack([X[handv], st])
        d = cKDTree(pts).query(X[T].mean(1))[0]
        contact |= (d < CONTACT) & ~onhand
        frames += 1
rep['contact'] = int((contact & ~(face | frame | small | neck | hand | sole)).sum())
# staff at rest beside the left hand? (sanity of the attachment frame)
W0 = model.world({}); st0 = (sp @ W0[staff_node].T)[:, :3]
print('staff samples', len(sp), 'rest: nearest left-hand vertex', round(float(cKDTree(P[np.unique(T[piece == HANDS[0]])]).query(st0)[0].min()), 4), 'm; frames', frames)
# OPEN_SMALL=1: open small pieces (mane cards above 1.25 m: group 7; robe tatters: group 8) are cut instead of kept.
# mpqem locks every open-border vertex, so a card keeps its outline and only interior vertices go.
cards = np.zeros(nf, bool); tatters = np.zeros(nf, bool)
if os.environ.get('OPEN_SMALL', '0') == '1':
    topo = a['topo']; TF = topo[T]
    from collections import defaultdict
    ec = defaultdict(int)
    for t in TF:
        for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            ec[(min(x, y), max(x, y))] += 1
    bv = np.zeros(topo.max() + 1, bool)
    for (x, y), k in ec.items():
        if k != 2:
            bv[x] = bv[y] = True
    for p_ in np.unique(piece[small]):
        m = piece == p_
        if not bv[TF[m].ravel()].any() or face[m].any() or frame[m].any():
            continue
        if c[m, 1].mean() > 1.25:
            cards |= m
        else:
            tatters |= m
    small &= ~(cards | tatters)
    rep['mane cards (cut)'] = int(cards.sum()); rep['tatters (cut)'] = int(tatters.sum())
keep = face | frame | small | neck | hand | sole | contact
group = np.zeros(nf, np.int64)
group[piece == LEGS] = 1
group[np.isin(piece, BOOTS)] = 2
group[((piece == MAIN) & (c[:, 1] > FACE_Y)) | (~np.isin(piece, (MAIN, LEGS, *BOOTS, *HANDS, *ARMS, PANEL, MASK, JAW)) & ~small)] = 3
group[onhand] = 4
group[np.isin(piece, ARMS)] = 5
group[piece == PANEL] = 6
group[cards] = 7
group[tatters] = 8
rep['kept total'] = int(keep.sum())
for gl in range(9):
    rep[f'group {gl} free'] = int(((group == gl) & ~keep).sum())
for k, v in rep.items():
    print(f'{k:20s} {v}')
np.savez(HERE / 'work' / f'glb_sets_{tag}.npz', keep=keep, group=group, face=face, contact=contact)
lab = np.where(keep, 1, 0); lab[face | frame] = 9; lab[~keep] = 2 + group[~keep]
np.save(HERE / 'work' / f'lab_sets_{tag}.npy', lab)
