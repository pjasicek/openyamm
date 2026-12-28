"""head_in.py: puts work/head/{body,s_skull}.npz (head_geo.py) into work/frozen, body geometry only renumbered. The state before lies in work/before_head and stays the source, so it may be run again."""
import shutil, sys
import numpy as np
from pathlib import Path
W = Path(__file__).resolve().parents[1] / 'work'; OLD, F, H = W / 'before_head/frozen', W / 'frozen', W / 'head'
a, b = np.load(OLD / 'body.npz'), np.load(H / 'body.npz'); hv = a['part'] < 8; hf = hv[a['f'][:, 0]]; vm = np.cumsum(~hv) - 1; fm = np.cumsum(~hf) - 1; n, m = int((~hv).sum()), int((~hf).sum())
assert np.array_equal(b['v'][:n], a['v'][~hv]) and np.array_equal(b['w'][:n], a['w'][~hv]) and np.array_equal(b['f'][:m], vm[a['f'][~hf]]) and np.array_equal(b['part'][:n], a['part'][~hv]) and np.array_equal(a['names'], b['names']) and np.array_equal(a['jx'], b['jx']) and (b['part'][n:] < 8).all()
g = dict(np.load(OLD / 'geo_Body.npz')); assert not hv[g['f']].any(); g.update(v=b['v'], f=vm[g['f']], fid=fm[g['fid']]); assert np.array_equal(np.sort(b['f'][g['fid']], 1), np.sort(g['f'], 1)); np.savez(F / 'geo_Body.npz', **g)
shutil.copy2(H / 'body.npz', F / 'body.npz'); [shutil.copy2(H / 's_skull.npz', x) for x in (F / 's_skull.npz', W / 's_skull.npz')]; (F / 'geo_Head.npz').unlink(missing_ok=True); print('in: body vertices, weights and faces unchanged', n, m, 'head faces', len(b['f']) - m)
