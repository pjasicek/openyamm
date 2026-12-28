"""throat_uv.py (28 Dec, allowed by the lead): the 78 faces of Throat (block behind the teeth, bar in the nose) and Throat.back (wall of the hood) shared one patch of 6 x 6 texels, so no paint could give them a gradient.
They get four small charts in free space of the head atlas, at least GAP texels from every other chart: side wall (left and right mirrored on each other), centre wall, block (front and back, left and right on each other), bar. Only their uv values in work/frozen/geo_Head.npz change.
The uv is a function of the position alone inside a chart, so vertices split only at the two seams of the wall. Writes work/throat_uv.json: the charts' places in picture pixels. Starts from work/before_uv/geo_Head.npz."""
import json, shutil, sys; from pathlib import Path; import numpy as np; from scipy import ndimage
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import raster
F = P / 'work/frozen/geo_Head.npz'; B = P / 'work/before_uv/geo_Head.npz'; B.parent.mkdir(exist_ok=True)
if not B.exists(): shutil.copy2(F, B)
N = 1024; GAP = 10; q = dict(np.load(B, allow_pickle=True)); pn = np.array([str(x) for x in q['parts']])[q['part']]; t = q['v'][q['f']]; c = t.mean(1); uv = q['uv'].copy()
uvp = uv * [1, -1] + [0, 1]; dark = np.char.startswith(pn, 'Throat'); eye = pn == 'Eye'; own = np.zeros((N, N), bool)
for i, r, k, b in raster.tri_raster(uvp[~dark & ~eye] * N, N, N): own[r, k] = True
back = pn == 'Throat.back'; bar = (pn == 'Throat') & (np.abs(t[..., 0]).max(1) < .01); block = (pn == 'Throat') & ~bar; side = back & (np.abs(c[:, 0]) > .034); mid = back & ~side; assert (side.sum(), mid.sum(), block.sum(), bar.sum()) == (12, 6, 36, 24), (side.sum(), mid.sum(), block.sum(), bar.sum())
AR = np.hypot(.044, .022) / .044          # the side walls run back at a slant: true width
CH = {'side': (side, .70, lambda x: ((np.abs(x[..., 0]) - .034) * AR, -x[..., 2])), 'mid': (mid, .68, lambda x: (x[..., 0], -x[..., 2])), 'block': (block, .70, lambda x: (np.abs(x[..., 0]), -x[..., 2] - .25 * x[..., 1])), 'bar': (bar, 1.0, lambda x: (x[..., 1] + x[..., 0], -x[..., 2] + .3 * x[..., 0]))}
rect = {}
for n in ('mid', 'side', 'block', 'bar'):
    k, d, f = CH[n]; a, b = f(t[k]); lo = np.array([a.min(), b.min()]); w, h = np.array([a.max(), b.max()]) - lo; best = None; free = ndimage.distance_transform_edt(~own); free = np.minimum(free, np.minimum.outer(np.minimum(np.arange(N) + 1, N - np.arange(N)), np.full(N, N))); free = np.minimum(free, np.minimum(np.arange(N) + 1, N - np.arange(N))[None])
    for turn in (0, 1):
        W, H = (int(np.ceil(x * 1000 * d)) + 1 for x in ((h, w) if turn else (w, h))); g = free > GAP; s = np.cumsum(np.cumsum(np.pad(g, ((1, 0), (1, 0))).astype(int), 0), 1); ok = s[H:, W:] - s[:-H, W:] - s[H:, :-W] + s[:-H, :-W] == W * H
        if ok.any():
            room = np.where(ok, ndimage.uniform_filter(free, 9)[:ok.shape[0], :ok.shape[1]], 9e9); r_, c_ = np.unravel_index(room.argmin(), room.shape); best = best or (turn, r_, c_, W, H)
    assert best, f'no room for {n}'
    turn, r_, c_, W, H = best; x, y = (a - lo[0]) * 1000 * d + .5, (b - lo[1]) * 1000 * d + .5; x, y = (y, x) if turn else (x, y); uv[k] = np.stack([(c_ + x) / N, 1 - (r_ + y) / N], -1); own[r_:r_ + H, c_:c_ + W] = True; rect[n] = [int(c_), int(r_), W, H]
    T = uv[k] * N; e, g_ = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; A = np.abs(e[:, 0] * g_[:, 1] - e[:, 1] * g_[:, 0]) / 2; ww = np.linalg.norm(np.cross(t[k][:, 1] - t[k][:, 0], t[k][:, 2] - t[k][:, 0]), axis=1) / 2 * 1e6; print(f'{n:6s} faces {k.sum():3d} turned {turn} place {rect[n]} texel per mm mean {(A.sum() / ww.sum()) ** .5:.2f} least {(A / ww).min() ** .5:.2f}')
assert np.array_equal(uv[~dark], q['uv'][~dark]); q['uv'] = uv.astype(q['uv'].dtype); np.savez(F, **q); (P / 'work/throat_uv.json').write_text(json.dumps(rect)); print('78 faces moved, all others keep their uv')
# the bar in the nose stood in front of the nose's floor and cut a square notch into it: its 14 vertices go 12 mm back (allowed by the lead), the lower end now lies in the bone. The skull is closed behind it. Normals, weights and faces stay.
BACK = .012; i = np.unique(q['f'][bar]); assert len(i) == 14 and not np.isin(q['f'][~bar], i).any()
for f in ('work/rig.npz', 'work/frozen/rig.npz', 'work/frozen/geo_Body.npz', 'work/frozen/geo_Head.npz'):
    o = P / 'work/before_uv' / f.replace('/', '_'); src = P / f
    if not o.exists(): shutil.copy2(src, o)
    z = dict(np.load(src, allow_pickle=True)); v0 = np.load(B, allow_pickle=True)['v']; v = z['v'].copy(); assert np.allclose(np.delete(v, i, 0), np.delete(v0, i, 0)); v[i] = v0[i] + np.array([0, BACK, 0]); z['v'] = v.astype(z['v'].dtype); np.savez(src, **z)
print('nose bar', len(i), 'vertices', BACK, 'm back')
