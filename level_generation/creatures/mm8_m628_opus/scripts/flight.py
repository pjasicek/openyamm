"""Height of each foot's lowest point and of the head in Run, per frame (mm), and the share of the cycle in the air. flight.py [Clip]"""
import sys
c = sys.argv[1] if len(sys.argv) > 1 else 'Run'; sys.argv = sys.argv[:1]
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/final.npz'); d = np.load(P / f'work/fin_{c}.npz'); PN = np.array([str(x) for x in g['parts']])[g['part']]; H = {}
M = np.einsum('njab,jcb->njac', d['R'], g['R']); T = d['p'] - np.einsum('njab,jb->nja', M, g['pos'])
for s, n in (('L', ('Bone.tarsus', 'Bone.instep', 'Bone.toe')), ('R', ('Shoe',))): u = np.unique(g['f'][[x.startswith(n) for x in PN]]); H[s] = np.einsum('vj,njva->nva', g['w'][u], np.einsum('njab,vb->njva', M, g['v'][u]) + T[:, :, None])[..., 2].min(1) * 1000
for s in 'LR': print(s, H[s].round().astype(int).tolist())
lo = np.minimum(H['L'], H['R']); print('head', (d['p'][:, [str(x) for x in g['names']].index('B_Head'), 2] * 1000).round().astype(int).tolist()); print(f'in the air {100 * (lo[:-1] > 8).mean():.0f} % of the cycle, highest {lo.max():.0f} mm')
