"""Puts the clips solved side by side (work/tmp/part_*.npz) into work/clips.npz: merge_clips.py fast|full <list as in c_clips.sh>."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; o = P / ('work/fast.npz' if sys.argv[1] == 'fast' else 'work/clips.npz'); D = dict(np.load(o)) if o.exists() else {}; [D.update(np.load(P / f'work/tmp/part_{k}.npz')) for k in sys.argv[2:]]; np.savez_compressed(o, **D); print('MERGED', {k[:-2]: len(v) for k, v in D.items() if k.endswith('|R')})
