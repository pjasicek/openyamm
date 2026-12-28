"""What shows through what, by picture (quick.py's triangle ids), every frame from eight sides: lining or legs in front of the outer mail, and any pixel of the hidden eyes. through.py [clip ...]"""
import sys; from multiprocessing import get_context
import numpy as np
_AV = list(sys.argv); A = [x for x in sys.argv[1:] if '=' not in x]; STEP = int(([x[5:] for x in sys.argv if x.startswith('step=')] or [1])[0]); sys.argv = sys.argv[:1]; from quick import Scene
VIEW = ('0/3', '45/20', '90/3', '135/20', '180/3', '-90/3', '0/80', '30/-25', '-30/-60')
def one(a):
    cl, f = a; o = []
    for v in VIEW:
        X, Z = [], []
        for s in (FULL, BARE): s.shot(cl, f, v, '~B_Pelvis+0,0,.75', 2.4, 420, 2); n = np.array([s.PN[i] for i in s.p] + ['Staff'] * 5000 + ['none']); X.append(n[s.ids]); Z.append(s.z.copy())
        m = (X[1] == 'Skirt') & (Z[1] - Z[0] < .07);          # further apart: a look in at the open hem
        o.append((int((m & (X[0] == 'SkirtIn')).sum()), int((m & np.isin(X[0], LEGS)).sum()), int((X[0] == 'Eye').sum())))
    return cl, f, o
ST = ([x[6:] for x in _AV if x.startswith('state=')] or [None])[0]; FULL, BARE = Scene(ST), Scene(ST, no='SkirtIn,Leg'); FULL.c = BARE.c = dict(FULL.c); FULL.g = dict(FULL.g); BARE.g = dict(BARE.g); LEGS = [x for x in FULL.PN if x.startswith('Leg')]
if __name__ == '__main__':
    J = [(c, f) for c in A or ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead') for f in range(0, len(FULL.c[c + '|R']), STEP * (6 if c == 'Standing' else 1))]
    with get_context('fork').Pool(8) as po: R = po.map(one, J, chunksize=4)
    for c in dict.fromkeys(j[0] for j in J):
        q = [r for r in R if r[0] == c]
        for k, n in enumerate(('lining', 'legs', 'eyes')): w = sorted(((o[k], f, VIEW[i]) for _, f, O in q for i, o in enumerate(O)), reverse=True); print(c, n, 'pixels in all', sum(x[0] for x in w), 'frames', len({x[1] for x in w if x[0]}), 'worst', w[:3] if w[0][0] else '-')
