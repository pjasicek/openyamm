"""Giant: the left hand's own finger split (fit_fingers.py) left the index, middle and ring chains 3-4 cm short of the
fingertips (grey tips in review/fingers_v1_L_*: no finger weight there) and put the ring and pinky bases deep in the
palm, while the right hand split cleanly. The two hands are near mirror images (L hand to the mirrored R hand: median
1.65 cm, p90 3.4 cm; scripts/diag_hand_sym.py), so the left chains are the right ones mirrored (x -> -x) and then
snapped onto the left skin by one rigid shift per finger: the mean of every centreline point's move to the centroid of the left skin vertices in a 1.6 cm thick
slab across the finger within 3.5 cm of it (the finger's own ring centre). The left finger pieces ('verts') are the
left skin vertices nearest each snapped chain (within 2 cm, past 30 % of the proximal phalanx). Rewrites work/fingers_fit.json['L'] (the old one is kept as
fingers_fit_Lsplit.json). Args: -- <rig blend>"""
import bpy, sys, os, json
import numpy as np
from mathutils.kdtree import KDTree
blend = sys.argv[sys.argv.index('--') + 1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
body = bpy.data.objects['Body']; me = body.data
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
PV = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', PV)
path = os.path.join(HERE, 'work', 'fingers_fit.json')
F = json.load(open(path))
json.dump(F['L'], open(os.path.join(HERE, 'work', 'fingers_fit_Lsplit.json'), 'w'))
Lskin = np.where((PV == 0) & (co[:, 0] > 0.3))[0]
kd = KDTree(len(Lskin))
for i, s in enumerate(Lskin):
    kd.insert(co[s], i)
kd.balance()
M = np.array([-1.0, 1.0, 1.0])
out = {'verts': {}}
for name, poly in F['R'].items():
    if name == 'verts':
        continue
    P = np.array(poly) * M
    new = []
    for k, p in enumerate(P):
        t = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]; t /= np.linalg.norm(t)
        near = np.array([Lskin[h[1]] for h in kd.find_range(p, 0.035)], dtype=int)
        if len(near):
            v = co[near] - p; m = np.abs(v @ t) < 0.008
            if m.sum() >= 4:
                c = co[near][m].mean(0); c -= t * ((c - p) @ t)        # stay on the slab's plane
                new.append(c); continue
        new.append(p)
    new = np.array(new)
    # one rigid shift per finger (the mean snap): per-point snaps zig-zag and lengthened the chains by up to 50 %
    new = P + (new - P).mean(0)
    out[name] = new.tolist()
    print('MIRRORFIT', name, 'mean snap cm', round(float(np.linalg.norm(new - P, axis=1).mean()) * 100, 2),
          'max', round(float(np.linalg.norm(new - P, axis=1).max()) * 100, 2), 'length cm',
          round(float(np.linalg.norm(np.diff(new, axis=0), axis=1).sum()) * 100, 1))
# left finger pieces: left skin vertices whose nearest chain is that finger's, within 2.0 cm of it and past 30 % of
# its proximal phalanx (finger_weights.py grows them through the mesh edges); mirrored right pieces mixed fingers
def seg_d(Pt, a, b):
    d = b - a; t = np.clip(((Pt - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(Pt - (a + np.outer(t, d)), axis=1)
names = [n for n in out if n != 'verts']
hand = Lskin[np.linalg.norm(co[Lskin] - np.mean([out[n][0] for n in names], axis=0), axis=1) < 0.25]
D = np.array([np.min([seg_d(co[hand], np.array(out[n][j]), np.array(out[n][j + 1])) for j in range(len(out[n]) - 1)], axis=0)
              for n in names])
own = np.argmin(D, axis=0)
for k, n in enumerate(names):
    a0, a1 = np.array(out[n][0]), np.array(out[n][3]); d0 = a1 - a0
    along = ((co[hand] - a0) @ d0) / (d0 @ d0)
    m = (own == k) & (D[k] < 0.020) & (along > 0.3)
    out['verts'][n] = [int(x) for x in hand[m]]
print('MIRRORFIT pieces', {n: len(v) for n, v in out['verts'].items()}, 'right', {n: len(v) for n, v in F['R']['verts'].items()})
F['L'] = out
json.dump(F, open(path, 'w'))
