"""Do the current work files open in full? whole.py"""
import json, struct, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parents[1] / 'work'
for f in [*W.glob('s_*.npz'), *W.glob('fin_*.npz'), *W.glob('clip_*.npz'), *(W / f'{n}.npz' for n in ('bow', 'rig', 'rig_real', 'final', 'final_all', 'hidden', 'film_final'))]:
    z = np.load(f, allow_pickle=True); [z[k].shape for k in z.files]
b = (W / 'body.glb').read_bytes(); assert struct.unpack('<I', b[8:12])[0] == len(b); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); print('all whole; body.glb clips', [a['name'] for a in j['animations']], 'final faces', len(np.load(W / 'final.npz')['f']))
