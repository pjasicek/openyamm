#!/usr/bin/env python3
"""Keep set and cut groups per LOD0 face of the jester (six primitives: body, three balls, left and right forearm with
hand; merged atlas, region mask R check (suit and cap), G skin, B boots, A small parts). Writes
work/glb_sets_<label>.npz (mpqem.py format, faces in primitive order) and review/sets_<label>*.png.
Exact (keep): the balls; every face that samples the skin or small-part regions (face, ears, neck, lips, eyes, teeth,
tongue, bells' gold) plus the cap faces within RIM m of them (the cap rim round the face); bells and other pieces of up
to SMALL faces; fingers (finger-dominant faces); palm faces within GRIP m of a posed ball at 10 Hz in any clip; soles.
Groups: 1 cap (head set and cap points: check region on B_Head), 2 hand (palm and back of hand outside the contact),
3 boots above the soles, 0 the rest (suit: legs, trunk, arms) at the ladder ratio.
Usage: make_sets.py <label>   (env GRIP 0.03, RIM 0.01, SMALL 250, SOLE 0.03)"""
import io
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
GRIP = float(os.environ.get('GRIP', '0.03')); RIM = float(os.environ.get('RIM', '0.01'))
SMALL = int(os.environ.get('SMALL', '250')); SOLE = float(os.environ.get('SOLE', '0.03'))
SRC = HERE / 'work/before/xeen_jester.glb'
doc, b = gb.read(SRC); node = next(n for n in doc['nodes'] if n.get('name') == 'Jester' and 'mesh' in n)
prims = gb.prims(doc, b, node['mesh'])
names = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
mat = next(m for m in doc['materials'] if m['name'] == 'Jester_A')
iv = doc['bufferViews'][doc['images'][doc['textures'][mat['extras']['openyamm_region_mask']['index']]['source']]['bufferView']]
mask = np.asarray(Image.open(io.BytesIO(bytes(b[iv.get('byteOffset', 0):iv.get('byteOffset', 0) + iv['byteLength']]))).convert('RGBA'), np.float64) / 255
H, Wd = mask.shape[:2]
BARY = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); BARY /= BARY.sum(1, keepdims=True)
g = Glb(str(SRC)); model = Model(g)
poses = []
for clip in model.clips:
    t1 = model.clip_times(clip)[-1]
    for t in np.append(np.arange(0, t1, 0.1), t1):
        poses.append([p for p, _ in model.skinned_positions(model.world(model.sample(clip, t)))])
KEEP, GROUP, WHY = [], [], []
log = Counter()
for pi, pr in enumerate(prims):
    T = pr['T']; P = pr['POSITION'].astype(float); UV = pr['TEXCOORD_0'].astype(float)
    J = pr['JOINTS_0']; W = pr['WEIGHTS_0'].astype(float)
    dom = J[np.arange(len(J)), W.argmax(1)]
    fname = np.array([names[Counter(dom[t]).most_common(1)[0][0]] for t in T])
    keep = np.zeros(len(T), bool); group = np.zeros(len(T), np.int64); why = np.full(len(T), '', object)
    def mark(m, w):
        new = m & ~keep; keep[m] = True; why[new] = w; log[w] += int(new.sum())
    if fname[0].startswith('Ball_') and (np.char.find(fname.astype(str), 'Ball_') >= 0).all():
        mark(np.ones(len(T), bool), 'ball')
    s = np.einsum('sk,fkc->fsc', BARY, UV[T])
    x = np.clip((s[..., 0] % 1 * Wd).astype(int), 0, Wd - 1); y = np.clip((s[..., 1] % 1 * H).astype(int), 0, H - 1)
    ch = mask[y, x]                                                       # (f, 4 samples, RGBA)
    region = ch.argmax(-1)                                                # dominant channel per sample
    check_all = (region == 0).all(1); skin_any = (region == 1).any(1) | (region == 3).any(1)
    # pieces
    key = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].reshape(-1); TF = key[T]; n = key.max() + 1
    r = np.concatenate([TF[:, 0], TF[:, 1], TF[:, 2]]); c = np.concatenate([TF[:, 1], TF[:, 2], TF[:, 0]])
    _, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
    fl = lab[TF[:, 0]]; size = Counter(fl); fsize = np.array([size[v] for v in fl])
    mark(fsize <= SMALL, 'small')
    onhead = np.isin(fname, ['B_Head', 'B_Neck'])
    face = onhead & ~check_all
    mark(face, 'face')
    C = P[T].mean(1)
    if face.any():
        d, _ = cKDTree(P[np.unique(T[face])]).query(C)
        mark(onhead & (d < RIM), 'rim')
    mark(np.char.find(fname.astype(str), 'Finger') >= 0, 'finger')
    mark((P[T][:, :, 1] < SOLE).all(1), 'sole')
    hand = np.isin(fname, ['B_L_Hand', 'B_R_Hand'])
    if hand.any():
        hf = np.flatnonzero(hand & ~keep); near = np.zeros(len(T), bool)
        ball_pi = [k for k, q in enumerate(prims) if k != pi and len(q['T']) <= 200]
        for pz in poses:
            hc = pz[pi][T[hf]].mean(1)
            for k in ball_pi:
                d, _ = cKDTree(pz[k][np.unique(prims[k]['T'])]).query(hc)
                near[hf[d < GRIP]] = True
        mark(near, 'grip')
    group[onhead & ~keep] = 1
    group[hand & ~keep] = 2
    group[np.isin(fname, ['B_L_Foot', 'B_R_Foot', 'B_L_Toe0', 'B_R_Toe0']) & ~keep] = 3
    print('PRIM', pi, len(T), 'kept', int(keep.sum()), 'groups', {gl: int(((group == gl) & ~keep).sum()) for gl in range(4)})
    KEEP.append(keep); GROUP.append(group); WHY.append(why)
keep = np.concatenate(KEEP); group = np.concatenate(GROUP); why = np.concatenate(WHY)
print('SETS', label, 'faces', len(keep), 'kept', int(keep.sum()), dict(log), 'free', int((~keep).sum()),
      'groups', {gl: int(((group == gl) & ~keep).sum()) for gl in range(4)})
np.savez(HERE / f'work/glb_sets_{label}.npz', keep=keep, group=group, lining=np.zeros(len(keep), bool),
         lined=np.zeros(len(keep), bool), why=why.astype(str))
# pictures: whole body and head, front / side / back / top
col = {'face': (90, 90, 200), 'rim': (40, 40, 120), 'finger': (200, 120, 200), 'ball': (0, 0, 0), 'small': (120, 80, 40),
       'sole': (60, 60, 60), 'grip': (230, 30, 30)}
gcol = {0: (200, 200, 200), 1: (240, 200, 60), 2: (60, 200, 90), 3: (60, 200, 220)}
P = np.concatenate([q['POSITION'].astype(float) for q in prims])
offs = np.cumsum([0] + [len(q['POSITION']) for q in prims])
T = np.concatenate([q['T'] + o for q, o in zip(prims, offs)])
C = P[T].mean(1)
S = 500
for tag, sel, cy, span in (('', np.arange(len(T)), 0.86, 1.9), ('_head', np.flatnonzero(C[:, 1] > 1.25), 1.5, 0.6)):
    im = Image.new('RGB', (S * 4, S), 'white'); d = ImageDraw.Draw(im)
    for k, (ax, sg, dep_ax, dsg) in enumerate(((0, 1, 2, 1), (2, 1, 0, 1), (0, -1, 2, -1), (0, 1, 1, 1))):
        dep = P[T][..., dep_ax].mean(1) * dsg
        for f in sel[np.argsort(dep[sel])]:
            cc = col[why[f]] if keep[f] else gcol[group[f]]
            if k < 3:
                pts = [(k * S + S / 2 + sg * P[T[f, i], ax] * S / span, S / 2 - (P[T[f, i], 1] - cy) * S / span) for i in range(3)]
            else:
                pts = [(k * S + S / 2 + P[T[f, i], 0] * S / span, S / 2 + P[T[f, i], 2] * S / span) for i in range(3)]
            d.polygon(pts, fill=cc, outline=tuple(int(v * 0.8) for v in cc))
    im.save(HERE / f'review/sets_{label}{tag}.png')
