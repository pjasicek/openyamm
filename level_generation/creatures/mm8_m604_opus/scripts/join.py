"""joins the clips made side by side (work/t_<name>.npz) -> work/clips_body.npz"""
import sys, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parents[1] / 'work'; O = W / 'clips_body.npz'; C = {}
if O.exists(): d = np.load(O); C = {k: d[k] for k in d.files}
for n in sys.argv[1:]:
    d = np.load(W / f't_{n}.npz'); C.update({k: d[k] for k in d.files})
np.savez(O, **C); print('JOINED', sorted({k.split('|')[0] for k in C}))
