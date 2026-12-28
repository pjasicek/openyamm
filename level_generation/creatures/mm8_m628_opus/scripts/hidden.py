"""Faces nobody can ever see: hidden.py (Blender, through bl.sh) -> work/hidden.npz (hide per face, key = hash of the mesh). Poses from work/film_final.npz (made with nothing hidden).
From nine points of every face, three of them right in its corners (a corner that shows beside the belt is a dark spike when the face is missing), rays go in 90 camera directions, in 26 poses of all clips; only the front side of a face blocks, as in the game. Bow, arrow, teeth and everything that is seen in more than MIN of the tests stay."""
import bpy, hashlib, math, sys
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; MIN = .0002; BC = np.array([(.7, .15, .15), (.15, .7, .15), (.15, .15, .7), (.95, .025, .025), (.025, .95, .025), (.025, .025, .95), (.49, .49, .02), (.49, .02, .49), (.02, .49, .49)]); z = np.load(P / 'work/final_all.npz', allow_pickle=True); d = np.load(P / 'work/film_final.npz'); F = z['f']; PN = [str(x) for x in z['parts']]; pn = [PN[i] for i in z['part']]; assert (d['f'] == F).all()
test = np.array([not n.startswith(('Bow', 'Teeth', 'Buckle', 'Button', 'Band', 'Glove.finger', 'Bone.finger', 'Bone.toe')) for n in pn]); arrow = np.array([n == 'Bow.Arrow' for n in pn]); N = 90
i = np.arange(170) + .5; ph = np.arccos(1 - 2 * i / 170); th = math.pi * (1 + 5 ** .5) * i; D = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]; D = D[(D[:, 2] > -.55) & (D[:, 2] < .9)]; FR = dict(Standing=(0, 30), Walk=(0, 9, 18, 27), Run=(0, 7, 14, 20), Attack=(4, 9, 14, 20, 27, 31, 36), Hit=(4, 8, 13, 18), Death=(8, 14, 20, 28, 42), Fidget=(20, 38)); seen = np.zeros(len(F)); tot = 0; idx = np.nonzero(test)[0]
fk = F[~arrow]; own = np.nonzero(~arrow)[0]; back = np.full(len(F), -1); back[own] = np.arange(len(own))
for c, fr in FR.items():
    for f in fr:
        v = d[c + '|v'][f].astype(float); T = v[fk]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; bvh = BVHTree.FromPolygons(v.tolist(), fk.tolist(), epsilon=0.); tot += 1; ex = Vector((0, 0, 0))
        for t in idx:
            if seen[t] > 60: continue
            k = back[t]; a, b, e = T[k]; O = [Vector(q + n[k] * 3e-4) for q in BC @ T[k]]
            for j in np.nonzero(D @ n[k] > .05)[0]:
                w = Vector(D[j])
                for o in O:
                    q = o; hit = False
                    for _ in range(12):
                        loc, nn, h, _d = bvh.ray_cast(q, w)
                        if h is None: break
                        if h != k and n[h] @ D[j] > 0: hit = True; break
                        q = loc + w * 2e-4
                    if not hit: seen[t] += 1
share = np.minimum(seen, 1e9) / (tot * len(D) * len(BC)); inner = np.array([n.startswith(('Bone.ribs', 'Bone.blade', 'Bone.neck', 'Bone.femur', 'Bone.breast', 'Bone.spine', 'Lining', 'Skull', 'Jaw', 'Dark', 'Sinew')) for n in pn]); hide = test & np.where(inner, share < .0012, (share < MIN) & (seen <= 12))      # behind ribs, hood and coat a face may show for one ray in a thousand; np.savez(P / 'work/hidden.npz', hide=hide, share=share, key=hashlib.sha256(F.tobytes() + np.round(z['v'], 5).tobytes()).hexdigest())
o = {}
for t in np.nonzero(hide)[0]: o[pn[t]] = o.get(pn[t], 0) + 1
print('HIDDEN', int(hide.sum()), 'left', int((~hide).sum()), o)
