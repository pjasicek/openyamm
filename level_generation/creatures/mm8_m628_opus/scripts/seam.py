"""First and last frame of every clip against Standing frame 0: largest joint shift (mm) and turn (degrees)."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/final.npz'); N = [str(x) for x in g['names']]; s = np.load(P / 'work/fin_Standing.npz')
for c in ('Attack', 'Hit', 'Death', 'Fidget'):
    d = np.load(P / f'work/fin_{c}.npz')
    for f in (0, -1):
        if c == 'Death' and f: continue
        a = np.linalg.norm(d['p'][f] - s['p'][0], axis=1) * 1000; t = np.degrees(np.arccos(np.clip((np.einsum('jab,jab->j', d['R'][f], s['R'][0]) - 1) / 2, -1, 1))); o = np.argsort(-a)[:4]; q = np.argsort(-t)[:4]; print(c, f, [(N[i], round(a[i], 1)) for i in o], [(N[i], round(t[i], 1)) for i in q])
