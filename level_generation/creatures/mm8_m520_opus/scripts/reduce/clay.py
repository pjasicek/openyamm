"""clay.py out.png [h=360] file.npz ... : far shapes beside LOD0 (first row), coloured by piece, in the poses that tell most; view = clip:frame:side."""
import sys; from pathlib import Path; sys.argv, A = [sys.argv[0], '1'], sys.argv[1:]
from shape import *; import shot
kw = dict(a.split('=', 1) for a in A if '=' in a); fs = [a for a in A[1:] if '=' not in a]; H_ = int(kw.get('h', 360)); VS = kw.get('v', 'Standing:20:front,Standing:20:side,Standing:20:back,Running:6:front,Attack:14:front,Attack:24:left,Attack:27:back,Death:30:front,Dead:0:up').split(',')
DD = dict(shot.DIR, front=(0, -1, .1), back=(0, 1, .15), side=(1, 0, .1), left=(1, -.15, .15), up=(.2, -.6, 1), low=(.3, -1, -.5)); mt = {n: collections.Counter(MATS[FP0 == n]).most_common(1)[0][0] for n in set(FP0)} if 'MATS' in globals() else None
if mt is None: from posed import MATS; mt = {n: collections.Counter(MATS[FP0 == n]).most_common(1)[0][0] for n in set(FP0)}
rows = []
for f in [None] + fs:
    if f is None: x0, t, w, m = V0, FC0, W0, MATS
    else: r = np.load(f); x0, t, w = r['v'], r['f'], r['w']; m = np.array([mt[n] for n in r['lab']])
    row = []
    for v in VS: c, i, d = v.split(':')[:3]; x = posed(x0, w, [(c, int(i), 0, 0)])[0]; q = posed(V0, W0, [(c, int(i), 0, 0)])[0]; row.append(np.asarray(shot.small(shot.view([(x, t, m)], DD[d], center=(q.min(0) + q.max(0)) / 2, wide=float(kw.get('wide', 0)) or float(np.ptp(q, axis=0).max()) * 1.04, h=H_ * 2, ao=4))))
    rows.append(shot.hcat(row, 2))
shot.save(shot.vcat(rows), A[0])
