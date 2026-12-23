"""Joins the clips that anim.sh built side by side: merge.py <clip> ... : work/parts/<clip>.npz into work/clips.npz"""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; f = P / 'work/clips.npz'; CL = dict(np.load(f)) if f.exists() else {}
for c in sys.argv[1:]:
    d = np.load(P / f'work/parts/{c}.npz'); CL.update({k: d[k] for k in d.files if k.split('|')[0] == c or (c == 'Death' and k.startswith('Dead|'))})
np.savez_compressed(f, **CL)
