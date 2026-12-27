"""spell_socket.py: puts the socket `Spell` at tune.json `spell` (metres from the left wrist along the fingers, across the palm, out of the palm) in work/frozen/rig.npz and clips.npz. May run again; export.py afterwards."""
import json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; Z = P / 'work/frozen'; o = json.loads((P / 'scripts/tune.json').read_text())['spell']; g = dict(np.load(Z / 'rig.npz')); c = dict(np.load(Z / 'clips.npz')); nm = [str(x) for x in g['names']]; s, j = nm.index('Spell'), nm.index('B_L_Hand'); H = g['handL']; n = H[0] + np.array(o) @ H[1:4]; off = g['R'][j].T @ (n - g['pos'][j]); print('moved mm', (np.linalg.norm(n - g['pos'][s]) * 1000).round(1)); g['pos'][s] = n
for x in list(c):
    if x.endswith('|p'): c[x][:, s] = c[x][:, j] + c[x[:-1] + 'R'][:, j] @ off
np.savez(Z / 'rig.npz', **g); np.savez(Z / 'clips.npz', **c)
