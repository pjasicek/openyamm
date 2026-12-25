"""Does the joint fit or fixup.py add flicker? Second difference of every cloth point (mm per frame squared): the solved cloth against the finished mesh, 99.9th percentile and worst with place."""
import numpy as np, contact
from contact import G, V, foll
from pathlib import Path
import sys; sys.argv = sys.argv[:1]; import sim
for c in ('Standing', 'Walking', 'Running', 'Attack', 'Cast', 'Fidget', 'Hit', 'Death'):
    Y = np.load(sim.P / f'work/cloth_{c}.npy'); X = np.stack([G.mesh(c, f)[sim.ALL] for f in range(G.n(c))]); d = lambda Q: np.linalg.norm(np.diff(Q, 2, axis=0), axis=2) * 1000; a, b = d(Y), d(X); f, i = np.unravel_index(b.argmax(), b.shape); print(f'{c:9s} solved {np.percentile(a, 99.9):5.0f} worst {a.max():5.0f} | finished {np.percentile(b, 99.9):5.0f} worst {b.max():5.0f} at f{f + 1} {sim.part[sim.ALL[i]]} {V[sim.ALL[i]].round(2).tolist()}')
