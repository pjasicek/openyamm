"""How much of the belt's front shows from the front in every frame: mm of its height hidden by the breastplate above and by the skirt below. beltview.py [clip ...]"""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1] / 'work'; g = np.load(P / 'rig.npz'); c = np.load(P.parent / __import__('os').environ.get('CLIPS', 'work/clips.npz')); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; BR, B, V, W = g['R'], g['pos'], g['v'], g['w']; PN = np.array([str(x) for x in g['parts']])[g['part']]
for k in sys.argv[1:] or ('Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget'):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, B); out = []; ang = []
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; q = (X - p[f, 0]) @ (R[f, 0] @ BR[0].T); front = q[:, 1] < -.10; res = []
        for x0 in (-.09, -.045, 0, .045, .09):             # five upright lines over the front of the belt
            m = front & (np.abs(X[:, 0] - p[f, 0, 0] - x0) < .035); z = lambda n: X[m & np.isin(PN, n), 2]; b = z(('Belt',)); pl, sk = z(('Plate_front',)), z(('Mailskirt', 'Rags'))
            if len(b) and len(pl) and len(sk): res.append((max(0, b.max() - pl.min()), max(0, sk.max() - b.min()), b.max() - b.min()))
        r = np.array(res); out.append((r[:, 0].mean(), r[:, 1].mean(), np.maximum(0, r[:, 2] - r[:, 0] - r[:, 1]).min()))
    o = (np.array(out) * 1000).round().astype(int); print(k, 'hidden by the plate', o[:, 0].tolist(), '\n   by the skirt', o[:, 1].tolist(), '\n   least open strip', o[:, 2].tolist())
