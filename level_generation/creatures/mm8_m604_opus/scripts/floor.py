"""Death on the floor, last step of the motion: chains, hair and body not under the floor on impact (the whole figure lifted a few mm for these frames), then the rear strip carried up joint by joint until it lies on it. floor.py -> work/clips.npz"""
from anim import *
d = dict(np.load(P / 'work/clips.npz')); R, p = d['Death|R'], d['Death|p']; n = len(R); hard = ~np.isin(BASE, ('LoinF', 'LoinB', 'Mantle', 'Hair'))
z = r.skin(R, p)[..., 2]; need = np.clip(.0015 - z[:, hard].min(1), 0, .02) * (np.arange(n) > 8); from scipy.ndimage import maximum_filter1d
need = np.where(need > .002, need, 0); up = gaussian_filter1d(maximum_filter1d(need, 5), 1.2); up[-6:] = 0; p[..., 2] += up[:, None]; print('lifted mm', (up * 1e3).round(1).tolist())
for q in 'BF':
    MV = np.flatnonzero(BASE == 'Loin' + q); W = r.W[MV]; J = [i for i, x in enumerate(NM) if x.startswith('B_Loin' + q)]; lift = np.zeros((n, len(J)))
    for it in range(80):
        low = np.clip(.003 - r.skin(R, p)[:, MV, 2], 0, None)
        if low.max() < 5e-4: break
        s = np.stack([(low * W[:, j]).max(1) for j in J], 1); lift = np.maximum(gaussian_filter1d(s, .6, axis=0), .6 * s); p[:, J, 2] += lift
    print('Loin' + q, 'rounds', it, 'lowest mm now', (r.skin(R, p)[:, MV, 2].min() * 1e3).round(1))
z = r.skin(R, p)[..., 2]; print('lowest per frame mm', (z.min(1) * 1e3).round(1).tolist()); d['Dead|R'], d['Dead|p'] = np.repeat(R[-1:], 2, 0), np.repeat(p[-1:], 2, 0); np.savez(P / 'work/clips.npz', **d)
MV = BASE == 'LoinB'; X = r.skin(R, p)[:, MV]; rel = np.einsum('fba,fvb->fva', R[:, 0], X - p[:, None, 0]); print('rear strip step mm', (np.linalg.norm(np.diff(rel, axis=0), axis=2).max(1) * 1e3).round().astype(int).tolist())
