#!/usr/bin/env python3
"""Per-face keep / group sets on the installed Giant LOD0 (one primitive, head material merged into the body atlas: head-set
UVs at u > 0.5) for mpqem.py: work/glb_sets_<tag>.npz.
- exact: every loose piece (beard, eyebrow and ear-tuft cards, eyes, tongue, teeth, rope belt, torn flaps: garments.py of the
  creature project), the whole head-set shell (face, ears, scalp: the brief keeps the face and beard exact, and the scalp carries
  the hair cards), the hands and fingers (dominant Hand/Finger weight, the polish pass's fist grip) grown WRIST rings into the
  wrap, the neck seam (body-set faces within NECK rings of the head set), the soles (a corner within SOLE m of the floor);
- group 3: feet (Foot/Toe dominant), group 0: the rest of the body shell (torso, arms, legs, trousers).
Usage: sets_giant.py <tag>"""
import os, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb  # noqa: E402
from cfg import SRC, NODE, HERE  # noqa: E402
E = lambda k, d: os.environ.get(k, d)
WRIST = int(E('WRIST', '1')); NECK = int(E('NECK', '1')); SOLE = float(E('SOLE', '0.012'))
tag = sys.argv[1]
doc, b = gb.read(SRC); node = next(n for n in doc['nodes'] if n.get('name') == NODE and 'mesh' in n)
joints = [doc['nodes'][j]['name'] for j in doc['skins'][node['skin']]['joints']]
pr = gb.prims(doc, b, node['mesh'])[0]
P, T, J, W, UV = pr['POSITION'].astype(float), pr['T'], pr['JOINTS_0'], pr['WEIGHTS_0'].astype(float), pr['TEXCOORD_0']
key = np.round(P, 6); _, wv = np.unique(key, axis=0, return_inverse=True); wv = wv.ravel(); FT = wv[T]; nW = wv.max() + 1
r = np.r_[FT[:, 0], FT[:, 1], FT[:, 2]]; c = np.r_[FT[:, 1], FT[:, 2], FT[:, 0]]
nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nW, nW)), directed=False); fl = lab[FT[:, 0]]
cnt = np.bincount(fl); main = fl == cnt.argmax(); pieces = ~main
headset = UV[T].mean(1)[:, 0] > 0.5
fw = np.zeros((len(T), len(joints)))
for k in range(3):
    for q in range(4):
        np.add.at(fw, (np.arange(len(T)), J[T[:, k], q]), W[T[:, k], q])
fw /= 3
jsum = lambda pred: fw[:, [i for i, n in enumerate(joints) if pred(n)]].sum(1)


def grow(sel, rings):
    sel = sel.copy()
    for _ in range(rings):
        vm = np.zeros(nW, bool); vm[FT[sel].ravel()] = True; sel |= vm[FT].any(1)
    return sel


head = main & headset
hand0 = main & (jsum(lambda n: 'Hand' in n or 'Finger' in n) > 0.5)
hand = grow(hand0, WRIST) & main
neck = grow(head, NECK) & main & ~head
sole = main & (P[T][:, :, 1].min(1) < P[:, 1].min() + SOLE)
foot = main & (jsum(lambda n: 'Foot' in n or 'Toe' in n) > 0.5)
keep = pieces | head | hand | neck | sole
group = np.zeros(len(T), int); group[foot] = 3
print(f'faces {len(T)}: pieces {int(pieces.sum())}, head shell {int(head.sum())}, hands {int(hand0.sum())} (+{int((hand & ~hand0).sum())} wrist rings), '
      f'neck {int(neck.sum())}, soles {int(sole.sum())}')
for g_ in (0, 3):
    print(f'  group {g_} free {int(((group == g_) & ~keep).sum())}')
print(f'protected share {keep.sum() / len(keep) * 100:.1f} % ({int(keep.sum())} of {len(keep)})')
np.savez(HERE / 'work' / f'glb_sets_{tag}.npz', keep=keep, group=group, lining=np.zeros(len(T), bool), lined=np.zeros(len(T), bool),
         pieces=pieces, head=head, hand=hand, neck=neck, sole=sole, foot=foot)
