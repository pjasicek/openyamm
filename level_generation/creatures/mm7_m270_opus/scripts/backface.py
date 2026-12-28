"""Gate for daylight at one-sided edges (panel round 2, points 13, 14, 17). The game draws front faces only: a line of sight that meets a BACK face first looks through the model. Two depth pictures per view (front faces, back faces),
1.5 mm a pixel, every frame of every clip (Standing and Fidget every 6th), 20 views. 'sky' = behind that back face there is nothing at all, 'deep' = the next front face lies more than 25 mm behind it. Numbers are cm2 of picture.
backface.py [clip ...] [state=folder] [step=n] [seen=file.npy: for every triangle of the frozen mesh (Body then Head) how many pixels of it are ever seen] [bad=file.npy: its bad pixels, sky and deep]"""
import sys; from multiprocessing import get_context
import numpy as np
A = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); sys.argv = sys.argv[:1]; from quick import Scene
VIEW = ('0/3', '30/3', '-30/3', '45/20', '-45/20', '60/-13', '-60/-13', '90/3', '-90/3', '110/15', '-110/15', '135/-20', '-135/-20', '150/20', '-150/20', '180/3', '30/-30', '-30/-30', '0/70', '180/60')
SIZE, RES = 2.1, 700; MM = SIZE / RES / 2 * 1000; EPS = .0015
FRONT, BACK = Scene(kw.get('state')), Scene(kw.get('state')); BACK.f = BACK.f[:, ::-1]; v, f, n, uv, cr = BACK.S; BACK.S = (v, f[:, ::-1], n, uv, cr); FRONT.tex = [t[::64, ::64] for t in FRONT.tex]; BACK.tex = FRONT.tex
for s in (FRONT, BACK): s.c = dict(s.c); s.g = dict(s.g)
NF = len(FRONT.f); NAME = np.array(FRONT.PN + ['Staff', 'none']); LAB = np.r_[FRONT.p, np.full(len(f), len(FRONT.PN))]
HARM, HOLL = np.char.startswith(NAME[LAB], 'WingIn'), np.char.startswith(NAME[LAB], 'Wing.')          # the wing is hollow and its flat inner sheet stands up to 5 mm out of the hollow: seen from outside it is culled and nothing is missing behind it; seen from inside the dark sheet follows at once behind the hollow plate
def one(a):
    cl, k = a; o = {}; seen = np.zeros(NF, int); bad = np.zeros((2, NF), int)
    for w in VIEW:
        FRONT.shot(cl, k, w, '~B_Pelvis+0,0,.92' if cl not in ('Death', 'Dead') else 'B_Spine', SIZE, RES, 2); zf, idf = FRONT.z.copy(), FRONT.ids.copy(); BACK.shot(cl, k, w, '~B_Pelvis+0,0,.92' if cl not in ('Death', 'Dead') else 'B_Spine', SIZE, RES, 2); zb, idb = BACK.z, BACK.ids; b = (idb >= 0) & (zb < zf - EPS) & ~HARM[idb]; sky = b & (idf < 0); deep = b & (idf >= 0) & (zf - zb > .025) & ~(HOLL[idb] & HARM[idf]); j = idf[(idf >= 0) & (idf < NF)]; seen += np.bincount(j, minlength=NF)
        for i_, (kind, m) in enumerate((('sky', sky), ('deep', deep))):
            q = idb[m]; bad[i_] += np.bincount(q[q < NF], minlength=NF)
            if m.any():
                for p, c in zip(*np.unique(LAB[idb[m]], return_counts=True)): o[(kind, NAME[p], w)] = c * MM * MM / 100
    return cl, k, o, seen, bad
if __name__ == '__main__':
    J = [(c, k) for c in A or ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead') for k in range(0, len(FRONT.c[c + '|R']), int(kw.get('step', 1)) * (6 if c in ('Standing', 'Fidget') else 15 if c == 'Dead' else 1))]
    with get_context('fork').Pool(8) as po: R = po.map(one, J, chunksize=2)
    tot = {}; ALL = {'sky': 0, 'deep': 0}; PC = {}
    for c, k, o, *_ in R:
        for (kind, p, w), x in o.items(): t = tot.setdefault((kind, p), [0, (0,), {}]); t[0] += x; t[1] = max(t[1], (round(float(x), 2), c, k, w)); t[2][c] = max(t[2].get(c, 0), x); ALL[kind] += x; PC[(kind, c)] = PC.get((kind, c), 0) + x
    n = len(R) * len(VIEW); print(f'BACKFACE pictures {n}; cm2 per picture: sky {ALL["sky"] / n:.3f} deep {ALL["deep"] / n:.3f}'); m = {c: sum(r[0] == c for r in R) * len(VIEW) for c in dict.fromkeys(j[0] for j in J)}; print('per clip', {c: {k: round(float(PC.get((k, c), 0)) / m[c], 3) for k in ('sky', 'deep')} for c in m})
    for (kind, p), t in sorted(tot.items(), key=lambda x: (x[0][0] != 'sky', -x[1][0])):
        if t[1][0] >= .05: print(f'  {kind:4s} {p:16s} mean {t[0] / n:.4f} worst {t[1]}', {c: round(float(x), 2) for c, x in sorted(t[2].items(), key=lambda x: -x[1])[:5]})
    if 'bad' in kw: np.save(kw['bad'], sum(r[4] for r in R))
    if 'seen' in kw: np.save(kw['seen'], sum(r[3] for r in R))
