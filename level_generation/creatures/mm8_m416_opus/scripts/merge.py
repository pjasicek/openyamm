import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; o = {}
for c in sys.argv[1:]: d = np.load(P / f'work/c_{c}.npz'); o.update({k: d[k] for k in d.files})
np.savez(P / 'work/clips.npz', **o); print(sorted({k.split('|')[0] for k in o}))
