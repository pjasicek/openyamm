"""uv_inside.py <lod1.npz>: faces of LOD1 whose texture triangle cuts across an inward bend of its map piece read the neighbour's colour (a blue spot on the shin). Only those faces are moved: the smallest shift, with a little shrinking if needed, that keeps them in their piece.
Positions, weights, normals and all other faces stay. Run with lod_repair_claude/venv/bin/python after lods.py."""
import sys; from pathlib import Path; f_ = Path(sys.argv[1]); sys.argv = sys.argv[:1]; sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, lods as L
from PIL import Image, ImageDraw; from scipy.ndimage import distance_transform_edt, binary_dilation
z = dict(np.load(f_)); B = np.array([(a, b, 24 - a - b) for a in range(25) for b in range(25 - a)]) / 24.; M = {s: np.asarray(Image.open(L.P / f'work/maps/{n}_basecolor.png').convert('RGB'), 'f4') for s, n in (('Body', 'm154'), ('Head', 'm154_head'))}; moved = 0
for p in np.unique(z['part']):
    if L.NM[p] in L.HEAD: continue      # the face stays as it is
    q = L.G[L.NM[p]]; A = M[q['set']]; H = len(A); lab = L.charts(q['uv'], q['ri']); k = np.flatnonzero(z['part'] == p); cen = q['uv'].mean(1); masks = {}
    for i in k:
        u = z['uv'][i]
        # the piece that holds all three corners best
        d = {l: sum(np.abs(q['uv'][lab == l].reshape(-1, 2) - c).sum(1).min() for c in u) for l in np.unique(lab)}; l = min(d, key=d.get)
        if l not in masks:
            im = Image.new('1', (H, H)); dr = ImageDraw.Draw(im); [dr.polygon([tuple(x) for x in t * H], fill=1, outline=1) for t in q['uv'][lab == l]]; m = binary_dilation(np.asarray(im)); masks[l] = m, distance_transform_edt(~m, return_indices=True)[1]
        m, ix = masks[l]; tex = lambda w: tuple(((B @ w) * H).astype(int).clip(0, H - 1).T[::-1])
        def worst(w): y, x = tex(w); o = ~m[y, x]; return np.abs(A[y, x] - A[ix[0][y, x], ix[1][y, x]]).max(1)[o].max() if o.any() else 0.
        e = worst(u)
        if e <= 24: continue
        best = None; c = u.mean(0)
        for s in (1., .9, .8, .65, .5):
            for r in range(0, 41, 2):
                for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
                    w = c + s * (u - c) + r / H * np.array([np.cos(a), np.sin(a)]); y, x = tex(w)
                    if m[y, x].all(): t = np.linalg.norm(w - u, axis=1).max() * H; best = (t, s, w) if best is None or t < best[0] else best
        print(L.NM[p], 'face', i, 'at', z['X'][z['f'][i]].mean(0).round(3), 'wrong by', round(float(e)), '->', 'no place found' if best is None else f'moved {best[0]:.1f} texels, size {best[1]}')
        if best: z['uv'][i] = best[2]; moved += 1
np.savez(f_, **z); print('moved', moved, 'of', len(z['f']))
