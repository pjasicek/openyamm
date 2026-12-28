"""Step 8d: the weights of reweight.py into the rig, the fitted clips into the clips. newrig.py <out clips> <clip ...>: work/tmp/weights.npz -> work/rig.npz and work/frozen/rig.npz (weights only); fit_<clip>.npz + clips_sim.npz -> out"""
import sys
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; w = np.load(P / 'work/tmp/weights.npz')['w']
for f in ('work/rig.npz', 'work/frozen/rig.npz'):
    z = dict(np.load(P / f)); pt = np.array([str(x).split('.')[0] for x in z['parts']])[z['part']]; m = pt == 'Mantle'; assert m.sum() == len(w); z['w'][m] = w; np.savez(P / f, **z)
d = dict(np.load(P / 'work/tmp/clips_sim.npz'))
for c in sys.argv[2:]: z = np.load(P / f'work/tmp/fit_{c}.npz'); d[c + '|R'], d[c + '|p'] = z['R'], z['p']
if 'Death' in sys.argv[2:]: d['Dead|R'], d['Dead|p'] = np.repeat(d['Death|R'][-1:], len(d['Dead|R']), 0), np.repeat(d['Death|p'][-1:], len(d['Dead|p']), 0)
np.savez(P / sys.argv[1], **d); print('weights and', sys.argv[2:], '->', sys.argv[1])
