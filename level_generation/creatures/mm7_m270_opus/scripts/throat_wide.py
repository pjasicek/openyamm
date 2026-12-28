"""After the freeze: the black lining behind the teeth fills the mouth from cheek to cheek (beside it the neck ring's gold and a vertebra showed at 1 m). Moves 18 vertices of Throat, which has no
painted texture, in work/rig.npz and in the frozen files; running it twice changes nothing."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz', allow_pickle=True); N = [str(x) for x in g['parts']]; i = np.nonzero(g['part'] == N.index('Throat'))[0][:18]
X = np.array([.0262, 0, -.0262, -.045, 0, .045] * 2 + [.027, 0, -.027, -.034, 0, .034])
for f in ('work/rig.npz', 'work/frozen/rig.npz', 'work/frozen/geo_Head.npz', 'work/frozen/geo_Body.npz'):
    z = dict(np.load(P / f, allow_pickle=True)); v = z['v']
    if len(v) != len(g['v']): print('left alone', f, v.shape); continue
    m = np.abs(v[i, 0] - X).max(); v[i, 0] = np.where(X == 0, v[i, 0], X); z['v'] = v; t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f); print(f, 'moved by mm', round(m * 1000, 1))
