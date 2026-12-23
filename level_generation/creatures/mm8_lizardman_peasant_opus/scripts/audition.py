"""Audition of the donor clips on the installed body -> work/aud.npz (verts per clip) for strips_np.py."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); from rt import *
P = Path(__file__).resolve().parents[1]; D = {k: np.load(P / f'work/don_{k}.npz') for k in DON}; o = D['old']
T = Target(o['names'], o['parent'], o['bind_R'], o['bind_p'], OLD, o['Standing|R'][0], o['Standing|p'][0]); S = {'f': o['f']}
dom = o['w'].argmax(1); nm = T.n; S['col'] = np.array([1 if nm[j].startswith('Right') and any(x in nm[j] for x in ('Arm', 'Hand', 'Digit', 'Thumb')) else 2 if nm[j].startswith('Left') and any(x in nm[j] for x in ('Arm', 'Hand', 'Digit', 'Thumb')) else 0 for j in dom])
def put(tag, R, p): S[tag] = skin(o['v'], o['w'], T.BR, T.Bp, R, p).astype('f4'); h = p[:, T.r['Rha']]; sp = np.linalg.norm(np.diff(h, axis=0), axis=1) * 30; print(tag, len(R), 'f; right hand peak m/s', sp.max().round(1), 'at', (sp.argmax() + .5) / 30, 'low mm', (S[tag][..., 2].min(1) * 1000).round().astype(int)[::4].tolist())
for c in ('Standing', 'Walk', 'Run', 'Sprint', 'Hit', 'Fidget', 'Death'): put('old_' + c, o[c + '|R'], o[c + '|p'])
for don, c, kw in __import__('json').loads((P / 'work/donor_clips.json').read_text())['audition']:   # donor, clip, options; not in git
    R, p, t = retarget(T, D[don], don, c, **kw); put(f'{don}_{c}', R, p)
np.savez(P / 'work/aud.npz', **S)
