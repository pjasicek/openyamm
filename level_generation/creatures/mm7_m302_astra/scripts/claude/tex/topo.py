"""topo.py: after mesh.py cut the thumb free and left out hidden faces: brings the frozen mesh (UVs, paint) to the new numbering. A kept face keeps its UVs and normals; a closing face takes a patch of its neighbour's paint. Starts from the frozen folder given as the source, so it can run again: topo.py <frozen before>"""
import sys
from pathlib import Path
import numpy as np
RECT = (72, 60)                                                 # texels round the thumb and along it
P = Path(__file__).resolve().parents[3]; F = P / 'work/tex/frozen'; A = Path(sys.argv[1]); t = np.load(P / 'work/claude/topo.npz'); s = np.load(P / 'work/claude/shape.npz', allow_pickle=True); old, cap, src, n0 = t['old'], t['cap'], t['src'], int(t['n0']); f = s['f']; r = dict(np.load(A / 'rig.npz', allow_pickle=True)); assert len(r['v']) == n0; ext = lambda x: x[src]; ref = np.where(old >= 0, old, cap)
for k in ('v', 'w', 'part'): r[k] = ext(r[k])
for k in ('mat', 'seen'): r[k] = r[k][ref]
r['f'] = f; names = [str(x) for x in r['names']]; r['w'] = np.array([[d.get(k, 0) for k in names] for d in s['w']]); np.savez(F / 'rig.npz', **r)
for k in ('Body', 'Head'):
    q = dict(np.load(A / f'geo_{k}.npz')); at = np.full(len(np.load(A / 'rig.npz', allow_pickle=True)['f']), -1); at[q['fid']] = np.arange(len(q['fid'])); m = np.flatnonzero(at[ref] >= 0); i = at[ref[m]]; c = cap[m] >= 0; o = {}
    for n, x in q.items():
        if n not in ('f', 'ri', 'fid', 'v'): o[n] = x[i].copy()
    o['f'] = f[m].copy(); o['ri'] = f[m].copy(); o['fid'] = m; o['v'] = ext(q['v']); o['uv'][c] = np.einsum('fkj,fjc->fkc', t['bar'][m][c], o['uv'][c])
    if c.any():
        o['n'][c] = s['n'][f[m][c]] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    ci = np.flatnonzero(c); oi = np.flatnonzero(~c)
    for i in ci:                                                # at the root the new faces share the normals of the old ones: no edge
        for z in range(3):
            j = np.argwhere(o['f'][oi] == o['f'][i, z])
            if len(j): x = o['n'][oi[j[:, 0]], j[:, 1]].mean(0); o['n'][i, z] = x / max(np.linalg.norm(x), 1e-9)
    tb = np.isfinite(t['tube'][m][:, 0, 0])
    if tb.any():                                                # the new thumb: a free rectangle of the atlas, painted by thumb_paint.py
        from PIL import Image, ImageDraw
        from scipy.ndimage import binary_dilation, uniform_filter
        N = 2048; im = Image.new('1', (N, N)); dr = ImageDraw.Draw(im); [dr.polygon([tuple(x) for x in u * [N, -N] + [0, N]], fill=1, outline=1) for u in q['uv']]; busy = binary_dilation(np.asarray(im), iterations=5); W_, H_ = RECT; I = np.pad(busy.astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0))); sm = I[H_:, W_:] - I[:-H_, W_:] - I[H_:, :-W_] + I[:-H_, :-W_]; sm = np.where((np.arange(sm.shape[0])[:, None] | np.arange(sm.shape[1])) & 1, 9 ** 9, sm); y, x = np.unravel_index(sm.argmin(), sm.shape); assert sm[y, x] == 0, ('no free place', sm.min()); uv = t['tube'][m][tb]; px = np.stack([x + 4 + uv[..., 0] * (W_ - 8), y + 4 + uv[..., 1] * (H_ - 8)], -1); o['uv'][tb] = (px - [0, N]) / [N, -N]; np.savez(P / 'work/tex/thumb_src/rect.npz', x=x, y=y, w=W_, h=H_, N=N); print('thumb chart at', x, y, RECT)
    np.savez(F / f'geo_{k}.npz', **o); print(k, len(m), 'faces,', int(c.sum()), 'closing')
