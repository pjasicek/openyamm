"""gaits.py: solves only Walk, Run and Sprint again (clips.py up to the one-shots, with calm.py) and writes work/bob/clips.npz, work/bob/mesh_clips.npz: all other clips are taken unchanged from work/before_bob/."""
import sys; from pathlib import Path; P_ = Path(__file__).resolve().parents[1]; s = (P_ / 'scripts/clips.py').read_text(); s = s[:s.index("if ONLY == ['Standing']")]; exec(compile(s.replace('__file__', repr(str(P_ / 'scripts/clips.py'))), 'clips.py', 'exec'))
B0 = P / ('work/bob' if ONLY else 'work/before_bob'); old, mo = dict(np.load(B0 / 'clips.npz')), dict(np.load(B0 / 'mesh_clips.npz'))      # ONLY=Sprint: the other two from the last run
for c in ('Walk', 'Run', 'Sprint'):
    if ONLY and c not in ONLY: continue
    for k in 'Rpt': a = old[f'{c}|{k}']; assert a.shape == OUTC[f'{c}|{k}'].shape; old[f'{c}|{k}'] = OUTC[f'{c}|{k}'].astype(a.dtype)
    print(c, 'loop closes to mm', np.abs(OUTC[c + '|p'][0] - OUTC[c + '|p'][-1]).max() * 1000, 'turn', np.abs(OUTC[c + '|R'][0] - OUTC[c + '|R'][-1]).max()); mo[c] = MESH[c]
np.savez_compressed(P / 'work/bob/clips.npz', **old); np.savez(P / 'work/bob/mesh_clips.npz', **mo); print('WROTE work/bob')
