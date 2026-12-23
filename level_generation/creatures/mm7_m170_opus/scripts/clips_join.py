"""work/clip_<name>.npz -> work/clips.npz"""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; o = {}; z = np.load(P / 'work/clip_Standing.npz'); o['Standing|R'], o['Standing|p'] = z['R'], z['p']
for c in ('Attack', 'Shoot', 'Cast', 'Hit', 'Fidget', 'Walk', 'Run', 'Death'):
    f = P / f'work/clip_{c}.npz'
    if f.exists(): z = np.load(f); o.update({k: z[k] for k in z.files})
np.savez_compressed(P / 'work/clips.npz', **o); print('clips.npz', sorted({k.split('|')[0] for k in o}))
