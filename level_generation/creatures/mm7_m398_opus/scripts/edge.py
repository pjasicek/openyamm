"""edge.py: which edge of the blade (sword x) looks down in the stand and leads the blow."""
from motion import *
c = np.load(P / 'work/clips.npz'); S = ix['Sword']; g = np.load(P / 'work/frozen/rig.npz')
for n, f in (('Standing', 0), ('Walking', 5), ('Attack', 21), ('Attack', 22), ('Attack', 23)):
    R = c[n + '|R'][f, S] @ g['R'][S].T if 0 else c[n + '|R'][f, S]; p = c[n + '|p']; print(n, f, 'x axis', R[:, 0].round(2), 'z axis (tip)', R[:, 2].round(2), 'y', R[:, 1].round(2))
    if n == 'Attack': t = lambda k: p[k, S] + c[n + '|R'][k, S] @ [0, 0, .5]; t2 = lambda k: p[k, S] + c[n + '|R'][k, S] @ [0, .5, 0]; v = t(f + 1) - t(f - 1); v2 = t2(f + 1) - t2(f - 1); print('   path . x', (unit(v) @ R[:, 0]).round(2), 'if tip is y:', (unit(v2) @ R[:, 0]).round(2))
