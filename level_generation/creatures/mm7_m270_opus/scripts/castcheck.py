"""The cast against the accepted state (work/accepted_panel2): path of the crystal, release, trunk, arms. Gate: crystal within 5 mm."""
import sys; from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; a, b = np.load(P / 'work/accepted_panel2/clips.npz'), np.load(P / 'work/clips.npz'); s = NM.index('Staff'); cr = lambda c: c['Attack|p'][:, s] + c['Attack|R'][:, s, :, 1] * .546; d = np.linalg.norm(cr(a) - cr(b), axis=1) * 1000; print('crystal off mm: most', d.max().round(1), 'at', int(d.argmax()), '; at the release f19', d[19].round(1), 'place', cr(b)[19].round(3))
for n in NM:
    if n.startswith(('Skirt', 'Eyes')) or 'Finger' in n: continue
    j = NM.index(n); q = np.linalg.norm(a['Attack|p'][:, j] - b['Attack|p'][:, j], axis=1) * 1000; r = np.degrees(np.arccos(np.clip((np.einsum('nab,nab->n', a['Attack|R'][:, j], b['Attack|R'][:, j]) - 1) / 2, -1, 1)))
    if q.max() > 2 or r.max() > 2: print(f'  {n:18s} mm {q.max():5.1f} f{q.argmax():2d}   deg {r.max():5.1f} f{r.argmax():2d}')
print('CAST', 'PASSED' if d.max() < 5 else 'failed')
