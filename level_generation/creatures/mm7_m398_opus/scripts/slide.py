"""slide.py: how far a planted boot slides, mm. Sole points lower than 6 mm in two frames running; gaits are moved forward by their bound stride. Prints the worst drift of a contact and the worst step between frames."""
from motion import *
c = np.load(P / 'work/clips.npz'); pn = np.array(PARTS)[part]
for name, stride in (('Standing', 0), ('Walking', 1.5), ('Running', 2.3), ('Sprint', 3.0), ('Attack', 0), ('Hit', 0), ('Fidget', 0)):
    A = skin(c[name + '|R'], c[name + '|p']); n = len(A); o = []
    for s in 'LR':
        V = A[:, pn == f'Boot.{s}'].copy(); V[..., 1] -= stride * (np.arange(n) / (n - 1))[:, None]; on = V[..., 2] < .006; both = on[1:] & on[:-1]; st = np.linalg.norm(np.diff(V[..., :2], axis=0), axis=2) * both
        dr = np.zeros(V.shape[1]); w = 0.
        for f in range(n - 1): dr = np.where(both[f, :, None], dr[:, None] if dr.ndim == 1 else dr, 0)[:, 0] if False else np.where(both[f], dr + st[f], 0); w = max(w, dr.max())
        o.append((round(w * 1000, 1), round(st.max() * 1000, 1), int(on.any(1).sum())))
    print(f'{name:9s} summed drift, worst step mm, frames on the floor  L {o[0]}  R {o[1]}  lowest {A[..., 2].min() * 1000:.1f}')
