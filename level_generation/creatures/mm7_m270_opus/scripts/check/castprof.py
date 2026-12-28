"""Side depth of the mail in the cast at the sprite's guide heights (guide pixel 2.53 mm): castprof.py <folder with clips.npz and rig.npz>.. -> mm model / sprite at f13 and f19"""
import sys; from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; H = (.768, .683, .605, .462, .261, .222, .154); W_ = {13: (258, 0, 311, 0, 600, 0, 0), 19: (228, 239, 273, 325, 584, 658, 778)}
for a in sys.argv[1:] or [str(P / 'work')]:
    c = np.load(Path(a) / 'clips.npz'); g = np.load(Path(a) / 'rig.npz', allow_pickle=True); s = np.nonzero(g['part'] == [str(x) for x in g['parts']].index('Skirt'))[0]; print(a)
    for f in (13, 19, 22):
        R, p = c['Attack|R'][f], c['Attack|p'][f]; A = R @ g['R'].transpose(0, 2, 1); T = p - np.einsum('jab,jb->ja', A, g['pos']); X = (np.einsum('vj,jab,vb->va', g['w'][s], A, g['v'][s]) + g['w'][s] @ T).reshape(60, 10, 3); r = []
        for i, z in enumerate(H): y = [q[j, 1] + (z - q[j, 2]) / (q[j + 1, 2] - q[j, 2]) * (q[j + 1, 1] - q[j, 1]) for q in X for j in np.nonzero((q[:-1, 2] - z) * (q[1:, 2] - z) < 0)[0]]; w = W_.get(f, (0,) * 7)[i]; r.append(f'{(max(y) - min(y)) * 1000:.0f}' + (f'/{w}' if w else ''))
        print(f'  f{f}', '  '.join(r))
