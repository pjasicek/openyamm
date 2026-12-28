"""Panel round 3, shape: 13 (hairline at both flanks), 14 (strip of background between the wing's rear gold edge and the back plate), 20 (hollow behind the teeth). A patch on the accepted state: always starts from work/accepted_gold (geometry), so running it
twice changes nothing; UVs and all other parts are kept. New faces use the points of the edges they close. Paid for with triangles that no line of sight ever meets (check/unseen.py -> work/unseen.npy)."""
import sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(P / 'scripts')); A = P / 'work/accepted_gold'
g = dict(np.load(A / 'work_rig.npz', allow_pickle=True)); geo = {w: dict(np.load(A / f'geo_{w}.npz', allow_pickle=True)) for w in ('Head', 'Body')}; PN = [str(x) for x in g['parts']]; NM = [str(x) for x in g['names']]; V, W, part, F, mat = (g[k].copy() for k in ('v', 'w', 'part', 'f', 'mat')); I = lambda n: np.nonzero(part == PN.index(n))[0]; fp = part[F[:, 0]]; un = np.load(P / 'work/unseen.npy'); gone = np.zeros(len(F), bool); touched = {'Tier.two'}; new = []
o = 0; hid = np.zeros(len(F), bool)
for w in ('Body', 'Head'): n = len(geo[w]['f']); hid[geo[w]['fid']] = un[o:o + n]; o += n
for n in ('Trim.neck', 'NeckPad', 'Neck.v6', 'Sinew.upperarm.L', 'Sinew.upperarm.R'): gone |= hid & (fp == PN.index(n))
back = I('Plate.back').reshape(15, 7); two = I('Tier.two').reshape(19, 4)
for c, b in ((18, 1), (0, 13)):          # 13: the tier's end shares the points and weights of the back plate itself (even 0.4 mm showed as a hairline where one looks along the plate): the pocket between the two is shut in every pose
    for r in range(4): V[two[c, r]] = V[back[b, r]]; W[two[c, r]] = W[back[b, r]]
ar = I('Trim.arch2').reshape(32, 5); tt = V[F[np.isin(fp, [PN.index('Tier.two'), PN.index('Plate.back')])]]; a_ = np.array([(i, j) for i in range(41) for j in range(41 - i)]) / 40; qs = np.einsum('kb,tbi->tki', np.c_[a_, 1 - a_.sum(1)], tt).reshape(-1, 3)
for k in range(32):          # and the arch's inner line at the flanks goes in behind the plate it lies on (it stood up to 5 mm off it)
    p = V[ar[k, 0]]; q = qs[np.linalg.norm(qs - p, axis=1).argmin()]
    if np.hypot(*p[:2]) > np.hypot(*q[:2]) - .0004 and abs(p[0]) > .07: h = q[:2] / np.hypot(*q[:2]); V[ar[k, 0]] = [q[0] - h[0] * .0015, q[1] - h[1] * .0015, p[2]]; print('arch', k, 'moved mm', round(float(np.linalg.norm(V[ar[k, 0]] - p) * 1000), 1)); touched.add('Trim.arch2')
for n, d in (('Tier.shelf', .012), ('Tier.shelf1', .010)):          # the dark shelves under both arches reach further in: their inner edge showed when he bends
    i = I(n)[1::2]; o_ = I(n)[0::2]; x = V[i]; assert (np.hypot(*x[:, :2].T) < np.hypot(*V[o_][:, :2].T)).all(), n; V[i, :2] -= x[:, :2] / np.hypot(*x[:, :2].T)[:, None] * d; V[i, 2] += .002; touched.add(n)
i = I('Throat')          # 20: the wall behind the teeth is a hollow, not a flat plane: its middle column goes 2 cm back; and it takes the darkest quiet spot of the head's own texture
V[i[[1, 7, 13]], 1] = [-.014, -.012, -.012]; V[i[[18, 19]], 1] = -.006; touched.add('Throat')
def black(q):
    from PIL import Image
    from scipy.ndimage import maximum_filter
    a = np.asarray(Image.open(P / 'work/maps/m270_head_basecolor.png').convert('RGB'), float).max(2); m = maximum_filter(a, 25); r_, c_ = np.unravel_index(m[20:-20, 20:-20].argmin(), m[20:-20, 20:-20].shape); print('black spot', m[r_ + 20, c_ + 20], (r_ + 20, c_ + 20)); c = np.array([(c_ + 20.5) / a.shape[1], 1 - (r_ + 20.5) / a.shape[0]]); k = np.isin(q['part'], [PN.index('Throat'), PN.index('Throat.back')]); q['uv'][k] = c + (np.array([(0, 0), (1, 0), (0, 1)]) - .33) * 6 / a.shape[0]
def zip_(a, b):          # two rows of points -> triangles, always the shorter next diagonal
    i = j = 0; f = []
    while i < len(a) - 1 or j < len(b) - 1:
        go = j == len(b) - 1 or (i < len(a) - 1 and np.linalg.norm(V[a[i + 1]] - V[b[j]]) <= np.linalg.norm(V[a[i]] - V[b[j + 1]])); f.append((a[i], b[j], a[i + 1]) if go else (a[i], b[j], b[j + 1])); i, j = (i + 1, j) if go else (i, j + 1)
    return np.array(f)
for sd, b in (('L', 0), ('R', 14)):          # 14: from the gold edge's inner line to the free edge of the back plate, both sides of it dark
    a = I(f'Trim.armb.{sd}').reshape(9, 5); f = zip_(a[:5, 4], back[b, 2:5]); x = V[f]; f = np.where((np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])[:, 1] < 0)[:, None], f[:, ::-1], f); new.append((f'Fill.wing.{sd}', np.vstack([f, f[:, ::-1]]), 'Body'))
if __name__ == '__main__':
    from shape_panel1 import normals
    keep = ~gone; fi = np.full(len(F), -1); fi[keep] = np.arange(keep.sum()); q = geo['Body']; kd = np.nonzero(q['part'] == PN.index('Core'))[0]; big = kd[np.argmax([abs(np.cross(u[1] - u[0], u[2] - u[0])) for u in q['uv'][kd]])]; spot = q['uv'][big].mean(0); Fn, mt = [F[keep]], [mat[keep]]
    black(geo['Head'])
    for q in geo.values():
        k = keep[q['fid']]
        for x in ('f', 'uv', 'n', 'part', 'lin', 'fid'): q[x] = q[x][k]
        q['fid'] = fi[q['fid']]
    for n, f, w in new:
        if n not in PN: PN.append(n)
        q = geo[w]; nf = sum(map(len, Fn)); Fn.append(f); mt.append(np.full(len(f), 0)); x = V[f]; fn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None]; m = len(f); uv = np.tile(spot + (np.array([(0, 0), (1, 0), (0, 1)]) - .33) * .003, (m, 1, 1)); q['f'] = np.vstack([q['f'], f]); q['uv'] = np.concatenate([q['uv'], uv]); q['n'] = np.concatenate([q['n'], np.repeat(fn[:, None], 3, 1)]); q['part'] = np.r_[q['part'], np.full(m, PN.index(n))]; q['lin'] = np.r_[q['lin'], np.full(m, True)]; q['fid'] = np.r_[q['fid'], nf + np.arange(m)]
    F = np.concatenate(Fn); g.update(v=V, w=W, part=part, f=F, mat=np.concatenate(mt), parts=np.array(PN)); r = dict(np.load(A / 'rig.npz', allow_pickle=True)); assert np.array_equal(r['v'], np.load(A / 'work_rig.npz')['v'])
    for w, q in geo.items(): q['v'] = V; q['ri'] = q['f']; q['parts'] = np.array(PN); assert np.array_equal(np.sort(F[q['fid']], 1), np.sort(q['f'], 1)), w; normals(q, V, F, part, PN, [n for n in touched if (q['part'] == PN.index(n)).any()])
    print('triangles', len(F), {w: len(q['f']) for w, q in geo.items()}, 'taken away', int(gone.sum()), 'new', sum(len(x[1]) for x in new)); assert len(F) <= 12000
    for f, z in (('work/rig.npz', g), ('work/frozen/rig.npz', g), ('work/frozen/geo_Head.npz', geo['Head']), ('work/frozen/geo_Body.npz', geo['Body'])): t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f)
