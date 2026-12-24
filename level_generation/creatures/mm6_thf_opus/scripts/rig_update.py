"""After a change of hair, face or another part that is not the cloak: work/rig.npz is written again from work/rig0.npz with the cloak's joints and weights of the last cloak_fit.py; clips stay (V)."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a, b = dict(np.load(P / 'work/rig0.npz')), dict(np.load(P / 'work/rig.npz')); n = a['w'].shape[1]; ck = [np.nonzero(x['part'] == [str(y) for y in x['parts']].index('Cloak'))[0] for x in (a, b)]
assert np.array_equal(a['src'], b['src']) and np.abs(a['v'][ck[0]] - b['v'][ck[1]]).max() < 1e-5 and np.array_equal(a['pos'], b['pos'][:n]), 'cloak or joints changed: run cloak.sh'
w = np.zeros((len(a['v']), b['w'].shape[1])); w[:, :n] = a['w']; w[ck[0]] = b['w'][ck[1]]; a.update({k: b[k] for k in ('names', 'parent', 'pos', 'R', 'donor')}, w=w); np.savez_compressed(P / 'work/rig.npz', **a); print('rig.npz', len(a['v']), len(a['f']))
