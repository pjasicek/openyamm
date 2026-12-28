"""Puts work/tmp/c_<name>.npz of run_clips.sh into work/clips.npz."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; o = {}
for k in ('Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    d = np.load(P / f'work/tmp/c_{k}.npz')
    for n in d.files:
        if n.split('|')[0] == k or k == 'Death' and n.startswith('Dead|'): o[n] = d[n]
np.savez_compressed(P / 'work/clips.npz', **o); print({k.split('|')[0]: len(v) for k, v in o.items() if k.endswith('|p')})
