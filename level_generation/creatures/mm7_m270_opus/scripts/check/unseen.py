"""Which triangles of the frozen mesh (Body then Head) nobody ever sees: 60 directions all round, from -45 to 75 degrees, 1 mm a pixel, close about the trunk and the head, every 3rd frame of every clip. Also counts a triangle whose BACK is met first: it hides something. -> work/unseen.npy (True = never met)"""
import sys; from pathlib import Path; from multiprocessing import get_context
import numpy as np
sys.argv = sys.argv[:1]; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from quick import Scene, P
S, B = Scene(), Scene(); B.f = B.f[:, ::-1]
for s in (S, B): s.c = dict(s.c); s.g = dict(s.g); s.tex = [t[::64, ::64] for t in s.tex]
r = np.random.default_rng(3); DIR = [f'{(i * 137.508) % 360 - 180:.0f}/{np.degrees(np.arcsin(-.7 + 1.66 * (i + .5) / 60)):.0f}' for i in range(60)]; NF = len(S.f)
def one(a):
    cl, k = a; o = np.zeros(NF, bool)
    for w in DIR[k % 3::3]:
        for at, sz in (('B_Spine1', .62), ('B_Head', .42)):
            for s in (S, B): s.shot(cl, k, w, at, sz, 620, 1); 
            i, j = S.ids, B.ids; o[i[(i >= 0) & (i < NF)]] = 1; m = (j >= 0) & (j < NF) & (B.z < S.z - .001); o[j[m]] = 1
    return o
if __name__ == '__main__':
    J = [(c, k) for c in ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death') for k in range(0, len(S.c[c + '|R']), 13 if c in ('Standing', 'Fidget') else 1)]
    with get_context('fork').Pool(8) as p: m = np.any(p.map(one, J, chunksize=2), 0)
    np.save(P / 'work/unseen.npy', ~m); n = np.array(S.PN)[S.p]; u, c = np.unique(n[~m], return_counts=True); print('never met', int((~m).sum()), {a: int(b) for a, b in sorted(zip(u, c), key=lambda x: -x[1])})
