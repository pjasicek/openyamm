"""headtest.py <clip> [old]: the head in every frame of a clip. Counts edges of the ears that cut vest, webbing, spines, arms or hands (new ears and, for comparison, the old ones of work/tmp/r4/before), measures the step at the neck border, and draws every frame from three sides with paint, the camera fixed to the head -> review/head/<clip>.png"""
import sys
from geo import *; import headpv, sets; from PIL import Image, ImageDraw
def load(root):
    g = np.load(root / 'work/frozen/rig.npz'); h, b, u = (np.load(root / f'work/frozen/{n}.npz') for n in ('geo_Head', 'geo_Body', 'tuftuv')); return g, h, b, u
def pose(g, c, k, v, w):
    R, p = c[0][k], c[1][k]; o = np.zeros_like(v)
    for j in np.flatnonzero(w.max(0) > 0): i = np.flatnonzero(w[:, j] > 0); o[i] += w[i, j, None] * ((v[i] - g['pos'][j]) @ (R[j] @ g['R'][j].T).T + p[j])
    return o
def edges_in(x, fe, T):
    e = np.unique(np.sort(np.concatenate([fe[:, [0, 1]], fe[:, [1, 2]], fe[:, [2, 0]]]), 1), axis=0); a, b = x[e[:, 0]], x[e[:, 1]]; l = np.linalg.norm(b - a, axis=1); k = l > 1e-6; t = T.ray(a[k], (b[k] - a[k]) / l[k][:, None])[0]; return int((t < l[k]).sum())
clip = sys.argv[1]; C = np.load(P / 'work/frozen/clips.npz'); c = C[clip + '|R'], C[clip + '|p']; sf = lambda w: w / w.sum(1, keepdims=True); S = {'new': load(P), 'old': load(P / 'work/tmp/r4/before')}; n = len(c[0]); cnt = {}
for tag, (g, h, b, u) in S.items():
    lab = b['lab'].astype(str); cloth = np.vstack([b['f'][~np.isin(lab, ['Torso'])], u['f']]); hf = h['f']; vr = g['v']; cc = vr[hf].mean(1); hl = h['lab'].astype(str) == 'Head'; ef = np.load(P / 'work/tmp/r4/newfaces.npz')['ear'] if tag == 'new' else hl & (np.abs(cc[:, 0]) > .088) & (cc[:, 2] > 1.722) & (cc[:, 2] < 1.85) & (cc[:, 1] < -.076) & (cc[:, 1] > -.122); w = sf(g['w'] * (g['w'] >= .004)); cnt[tag] = [edges_in(X, hf[ef], Tree(X, cloth)) for X in (pose(g, c, k, vr, w) for k in range(n))]
print(clip, n, 'frames; ear edges through cloth, web, arms: new', cnt['new'], 'most', max(cnt['new']), '; old', cnt['old'], 'most', max(cnt['old']))
g, h, b, u = S['new']; w = sf(g['w'] * (g['w'] >= .004)); hf, bf = h['f'], np.vstack([b['f'], u['f']]); UV = h['uv'].reshape(-1, 3, 2), np.vstack([b['uv'].reshape(-1, 3, 2), u['uv'].reshape(-1, 3, 2)]); N0 = np.vstack([h['n'].reshape(-1, 3, 3), b['n'].reshape(-1, 3, 3), u['n'].reshape(-1, 3, 3)]); F = np.vstack([hf, bf]); nh = len(hf); im = [np.asarray(Image.open(P / f'work/maps/{f}.png').convert('RGB'), 'f4') / 255 for f in ('m468_head_basecolor', 'm468_basecolor')]; j = [str(x) for x in g['names']].index('B_Head')
def tex(i, bc, nn, col):
    for m, q, a in ((i < nh, UV[0], im[0]), (i >= nh, UV[1], im[1])):
        if m.any(): t = (q[i[m] - (0 if a is im[0] else nh)] * bc[m][..., None]).sum(1); s = a.shape[0]; col[m] = a[((1 - t[:, 1]) * s).astype(int) % s, (t[:, 0] * s).astype(int) % s]
    return col, nn
rows = []; Z = 230
for k in range(n):
    X = pose(g, c, k, g['v'], w); A = c[0][k][j] @ g['R'][j].T; X = (X - c[1][k][j]) @ A + g['pos'][j]; T = Tree(X, F); q = [headpv.shot(X, F, T, N0, v, Z, tex) for v in ((-35, 0, 0, 1.755, .15), (-90, 0, .02, 1.755, .15), (120, 10, 0, 1.755, .17))]; t = Image.fromarray((np.concatenate(q, 1) * 255).astype('u1')); ImageDraw.Draw(t).text((4, 4), f'{clip} {k}', fill=(255, 255, 0)); rows.append(np.asarray(t))
while len(rows) % 3: rows.append(np.zeros_like(rows[0]))
(P / 'review/head').mkdir(exist_ok=True, parents=True); page = 24
for p in range(0, len(rows), page): r = rows[p:p + page]; Image.fromarray(np.concatenate([np.concatenate(r[i:i + 3], 1) for i in range(0, len(r), 3)], 0)).save(P / f'review/head/{clip}_{p // page}.png')
