"""thigh_gate.py [clip ...] (FILE=, RIGF= env): both thigh bones against all the cloth of the breeches (outside and lining), every frame: edges of either through faces of the other, how deep (mm), where on the bone (bind height, sprite px). Limit 0.5 mm.
A bone that merely stands in the open slit cuts no triangle and does not count."""
import os, sys
import solid; from solid import *
c = np.load(os.environ.get('FILE', P / 'work/clips.npz')); CLIPS = sys.argv[1:] or ['Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead']; bad = []; U = .00955
if 'RIGF' in os.environ: q = np.load(os.environ['RIGF']); motion.V[:], motion.W[:] = q['v'], q['w']
cl = np.isin(FN, ['Breeches', 'Lining.breeches'])
for k in CLIPS:
    R, p = c[k + '|R'], c[k + '|p']; A = skin(R, p); n = len(R)
    for s in 'LR':
        F_ = FC[cl & ((V[FC][:, :, 0].mean(1) > 0) == (s == 'L'))]; E_ = edges(F_); u, f, e = MESH['thigh' + s]; o = []; zs = []
        for i in range(n):
            x = A[i]; a, b = through(x[u], e, x, F_), through(x, E_, x[u], f); m = max(a, b, key=lambda t: t[1]); o.append(m[1])
            if m[1] > .5: j = ix[f'B_{s}_Thigh']; zs.append((R[i, j] @ BR[j].T).T @ (m[2] - p[i, j]) + Bp[j])
        o = np.array(o); h = np.flatnonzero(o > .5); bad += [f'{k} {s}'] * int(len(h) > 0); print(f"{'FAIL' if len(h) else 'ok  '} {k:9s} thigh bone {s} in the cloth: worst {o.max():5.1f} mm at f{o.argmax()}, frames {h.tolist()}" + (f', at bind z px {min(z[2] for z in zs) / U:.0f}..{max(z[2] for z in zs) / U:.0f}' if zs else ''))
print('THIGH', 'FAIL' if bad else 'PASS', bad)
