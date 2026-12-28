"""Runs of covered pixels per row, sprite against the model in Standing at the sprite's scale (206 rows = her height): the numbers under the limb table."""
from view import *
from PIL import Image
S = 1.7476 / 206; N = P.parent / 'mm7_m214/native'
M = Model(face=False); c = np.load(P / 'work/cr/clips.npz'); v, n = M.pose(c['Standing|R'][0], c['Standing|p'][0], 1.); bow = ~np.isin(M.p[M.f[:, 0]], ['Bow', 'String', 'Arrow.live', 'Quiver', 'Arrows', 'Fletching', 'Feather'])
def runs(r): d = np.diff(np.r_[0, r.astype(int), 0]); return [int(b - a) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if b - a > 2]
H = v[bow_v][:, 2].max() if (bow_v := np.unique(M.f[bow])).size else 0; print('height', H)
for nm, az in (('aa0', 0), ('aa1', -45), ('aa2', -90), ('aa3', -135), ('aa4', 180)):
    a = np.array(Image.open(N / f'm214{nm}.png').convert('RGBA'))[..., 3] > 0; a = a[50:256]
    z = (206 - np.arange(206) - .5) * S; im = M.draw(v, n, az, 0, np.array([0, 0, 206 * S / 2]), 206 * S, 824, 1, ('Arrow.live',), 0, only=bow); bg = im[0, 0]; m = np.abs(im - bg).max(-1) > .02; m = m[2::4]; w = [[x / 4 for x in runs(r)] for r in m]
    print(nm, 'row z(m) | sprite px | model px')
    for y in (24, 28, 118, 124, 130, 136, 142, 148, 154, 160, 166, 172, 180, 184, 188, 192): print(f'  {y:4d} {z[y]:.2f} | {runs(a[y])} | {[round(q, 1) for q in w[y]]}')
