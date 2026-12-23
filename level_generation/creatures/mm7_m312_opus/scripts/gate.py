"""gate.py [clip...]: every frame on the skinned mesh. Edges of A that cross faces of B; depth = how far A's crossed vertices lie behind B's surface. Floor, foot slide, seams (first and last frame), wrists."""
from mot import *
import sys
from scipy.spatial.transform import Rotation as Ro
d = np.load(P / 'work/clips.npz'); d = {k: d[k] for k in d.files}; fp = part[F_[:, 0]]; EX = ('Bodice', 'Frill', 'Skirt', 'Apron', 'Band', 'Pocket', 'Bow')
def faces(*n): return F_[np.isin(fp, [i for i, x in enumerate(PARTS) if x in n or x.split('.')[0] in n])]
CAPV = (part == PARTS.index('Skirt')) & (abs(V[:, 2] - .42) < .013); SHO = np.array([.190, -.020, 1.258]); BALLV = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith('Sleeve')]) & (np.linalg.norm(V * [1, 1, 1] - SHO * np.c_[np.sign(V[:, 0]), np.ones((len(V), 2))], axis=1) < .093); OUTER = lambda f: f[~CAPV[f].any(1) & ~BALLV[f].any(1)]
def edg(f): e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); return np.unique(e, axis=0)
PAIR = []
for s, o in (('R', 'L'), ('L', 'R')):
    PAIR += [(f'hand {s} : dress', (f'Hand.{s}',), EX), (f'hand {s} : head', (f'Hand.{s}',), ('Skin', 'Hair', 'Ringlets', 'Bun')), (f'hand {s} : other arm', (f'Hand.{s}',), (f'Hand.{o}', f'Sleeve.{o}', f'Cuff.{o}')), (f'cuff {s} : dress', (f'Cuff.{s}',), EX), (f'sleeve {s} : dress', (f'Sleeve.{s}',), EX[1:]), (f'sleeve {s} : head', (f'Sleeve.{s}', f'Cuff.{s}'), ('Skin', 'Hair', 'Bun'))]
PAIR += [('scissors : her', ('Scissors',), ('Bodice', 'Frill', 'Skirt', 'Band', 'Skin', 'Hair', 'Bun', 'Ringlets', 'Sleeve', 'Cuff', 'Hand.L')), ('ringlets : dress', ('Ringlets',), ('Bodice', 'Frill', 'Sleeve')), ('legs : skirt', ('Leg', 'Shoe'), ('Skirt', 'Apron')), ('shoes : dress hem', ('Shoe',), ('Bow',))]
def one(c):
    txt = []
    def P_(*a, end='\n'): txt.append(' '.join(map(str, a)) + end)
    R, p = d[c + '|R'], d[c + '|p']; X = skin(R, p); P_(f'== {c}: {len(R)} frames, floor mm {X[..., 2].min() * 1000:.0f}', end='')
    if c not in ('Death', 'Dead', 'Walking', 'Running'):
        q = [np.degrees(Ro.from_matrix(R[a] @ T_(d['Standing|R'][0])).magnitude()).max().round(1) for a in (0, -1)]; P_('  first/last frame off the stand deg', q, end='')
        sl = []
        for S_ in 'LR': k = sel('Shoe.' + S_); k = k[V[k, 2] < .02]; sl.append(np.linalg.norm(X[:, k, :2] - X[:1, k, :2], axis=2).mean(1).max() * 1000)
        P_('  shoes move mm', np.round(sl), end='')
    P_('')
    for n, a, b in PAIR:
        fa, fb = OUTER(faces(*a)), OUTER(faces(*b)); e = edg(fa); out = []
        for f in range(len(R)):
            T = Tree(X[f], fb); o, q = X[f][e[:, 0]], X[f][e[:, 1]]; v = q - o; l = np.linalg.norm(v, axis=1); t, i, _ = T.ray(o, v / np.maximum(l, 1e-9)[:, None]); k = np.where(np.isfinite(t) & (t < l) & (t > 0))[0]
            if not len(k): out.append((0, 0.)); continue
            dr = (v[k] * T.fn[i[k]]).sum(1); dep = np.where(dr < 0, (l[k] - t[k]) * -dr / l[k], t[k] * dr / l[k]); out.append((len(k), dep.max() * 1000))
        out = np.array(out); m = out[:, 0] > 0
        if m.any(): P_(f'   {n:22s} frames {m.sum():3d}  edges max {int(out[:, 0].max()):3d}  depth mm max {out[:, 1].max():5.1f} at {out[:, 1].argmax()}   ' + ','.join(map(str, np.where(m)[0][:14])))
    return ''.join(txt)
if __name__ == '__main__':
    import subprocess
    a = sys.argv[1:]
    if a[:1] == ['-one']: print(one(a[1]), end='')
    else:
        for q in [subprocess.Popen([sys.executable, __file__, '-one', k], stdout=subprocess.PIPE, text=True) for k in a or [k[:-2] for k in d if k.endswith('|R') and k != 'Dead|R']]: print(q.communicate()[0], end='', flush=True)
