"""Point 6: fingers in the wood and fingers against the mail, Attack, now and in the accepted state. contact.py -> table (mm, frame)."""
import sys; from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); sys.argv = ['gate.py']
import gate as G
MAIL = G.Set('Skirt'); SHAFT = .0175
new = G.c; old = dict(np.load(P / 'work/accepted_panel2/clips.npz'))
print('parts of the hands', {s: len(G.HAND[s].v) for s in 'LR'}, 'staff z range', G.STV[:, 2].min().round(2), G.STV[:, 2].max().round(2))
r = np.linalg.norm(G.STV[:, :2] - np.median(G.STV[:, :2], 0), axis=1)
wood = [p for p in G.PN if 'taff' in p]; print(wood)
res = {}
for name, c in (('now', new),) + ((('before', old),) if len(old['Attack|p'][0]) == len(G.NM) else ()):
    G.c.clear() if False else None; keep = G.c
    G.c = c
    for f in range(10, 36):
        X = G.pose('Attack', f); i = G.ix['Staff']; R, p = c['Attack|R'][f, i], c['Attack|p'][f, i]
        for s in 'LR':
            q = (X[G.HAND[s].v] - p) @ R; on = (q[:, 2] > -.05) & (q[:, 2] < 2); 
            ax = [k for k in range(3) if np.ptp(G.STV[:, k]) > 1][0]; o = [k for k in range(3) if k != ax]
            d = np.hypot(q[:, o[0]], q[:, o[1]]); k = d.argmin(); w = (SHAFT - d[k]) * 1000
            m = G.depth(X[G.HAND[s].v], MAIL, X); res.setdefault((name, s), []).append((f, round(w, 1), round(m[0] * 1000, 1)))
    G.c = keep
for k, v in res.items(): print(k, 'wood mm', [(f, w) for f, w, m in v if w > .5], '| mail mm', [(f, m) for f, w, m in v if m > .5])
