"""through.py [clip...]: on the skinned mesh, how far legs, shoes and hands stick out of the skirt (front faces of leg parts seen first from outside), per clip"""
from mot import *
import sys
d = np.load(P / 'work/clips.npz'); d = {k: d[k] for k in d.files}; OK = [i for i, n in enumerate(PARTS) if n.split('.')[0] in ('Leg', 'Shoe')]; SKP = [i for i, n in enumerate(PARTS) if n in ('Skirt', 'Apron')]; fp = part[F_[:, 0]]; Fs = F_[np.isin(fp, SKP)]
for c in sys.argv[1:] or [k[:-2] for k in d if k.endswith('|R')]:
    R, p = d[c + '|R'], d[c + '|p']; X = skin(R, p); L = np.unique(F_[np.isin(fp, OK)]); worst = []
    ax = (p[:, ix['B_Pelvis']], None)
    for f in range(len(R)):
        # a leg vertex is outside when the ray from the skirt's axis to it meets the skirt before it
        up = R[f, 0] @ BR[0].T @ np.array([0, 0, 1.]); o0 = p[f, 0]; Y = X[f, L]; nodes = np.array([(p[f, SK[:, k]]).mean(0) for k in range(4)] + [(p[f, SK[:, 3]] + (R[f, SK[:, 3]] @ BR[SK[:, 3]].transpose(0, 2, 1) @ (BE[SK[:, 3]] - Bp[SK[:, 3]])[..., None])[..., 0]).mean(0)]); s = np.clip(((Y - nodes[0]) @ un(nodes[-1] - nodes[0])) / np.linalg.norm(nodes[-1] - nodes[0]), 0, 1); ok = s < .93; C = np.c_[[np.interp(s, np.linspace(0, 1, 5), nodes[:, a]) for a in range(3)]].T; v = Y - C; l = np.linalg.norm(v, axis=1); T = Tree(X[f], Fs); dr = un(v); t, i, _ = T.ray(C, dr); t = np.nan_to_num(t, nan=9.); b = np.where((t < l) & ((T.fn[i] * dr).sum(1) > 0) & ok, l - t, 0); worst.append(b.max())
    w = np.array(worst) * 1000; print(f'{c:9s} worst mm {w.max():5.0f} at {w.argmax()}  frames over 3 mm {(w > 3).sum()}/{len(w)}')
