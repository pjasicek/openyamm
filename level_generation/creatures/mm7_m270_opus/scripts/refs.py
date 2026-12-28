"""refs.py: colour references from the bitmaps -> work/repaint/ref_body.png, ref_head.png, ref_staff.png, tiers.png (front, three-quarter, side and back in the three palettes); prints the palette entries that differ."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/repaint'; O.mkdir(exist_ok=True); N = P.parent / 'mm7_m270/native'
pal = {k: np.frombuffer((R / f'assets_dev/worlds/mm7/textures/pal27{i}.act').read_bytes()[:768], 'u1').reshape(-1, 3).astype(int) for i, k in ((1, 'a'), (2, 'b'), (3, 'c'))}
def idx(f): a = np.array(Image.open(N / f).convert('RGBA')).astype(int); d = np.abs(a[..., None, :3] - pal['a'][None, None]).sum(-1); i = d.argmin(-1); return i, a[..., 3] > 0, d.min(-1)
fr = [idx(f'm270sa{i}.png') for i in (0, 1, 2, 4)]; print('palette error', [int(e[m].max()) for _, m, e in fr]); rows = []
for k in 'abc':
    im = []
    for i, m, _ in fr: x = np.where(m[..., None], pal[k][i], 118).astype('u1'); im.append(x)
    H = max(x.shape[0] for x in im); im = [np.pad(x, ((H - x.shape[0], 0), (0, 0), (0, 0)), constant_values=118) for x in im]; rows.append(np.concatenate(im, 1))
T = np.concatenate(rows, 0); Image.fromarray(T).resize((T.shape[1] * 3, T.shape[0] * 3), Image.LANCZOS).save(O / 'tiers.png'); A = Image.fromarray(rows[0]); A.resize((A.width * 5, A.height * 5), Image.LANCZOS).save(O / 'ref_body.png')
a = np.array(rows[0]); ys = np.nonzero((np.abs(a.astype(int) - 118).max(2) > 0).any(1))[0]; y0 = ys[0]; h = Image.fromarray(a[y0:y0 + 75]); h.resize((h.width * 6, h.height * 6), Image.LANCZOS).save(O / 'ref_head.png')
i, m, _ = fr[2]; x = np.where(m[..., None], pal['a'][i], 118).astype('u1'); xs = np.nonzero(m.any(0))[0]; c = Image.fromarray(x[y0 if 0 else np.nonzero(m.any(1))[0][0]:, max(xs[-1] - 45, 0):xs[-1] + 4]); c.resize((c.width * 6, c.height * 6), Image.LANCZOS).save(O / 'ref_staff.png')
cnt = sum(np.bincount(i[m], minlength=256) for i, m, _ in fr); d = np.abs(pal['a'] - pal['b']).sum(1) + np.abs(pal['a'] - pal['c']).sum(1); u = [j for j in range(256) if cnt[j] and d[j] > 12]; s = [j for j in range(256) if cnt[j] and d[j] <= 12]; print('share of pixels that change', round(cnt[u].sum() / cnt.sum(), 2)); [print(j, cnt[j], pal['a'][j], pal['b'][j], pal['c'][j]) for j in sorted(u, key=lambda j: pal['a'][j].sum())[::4]]; print('same:', [(pal['a'][j].tolist(), int(cnt[j])) for j in sorted(s, key=lambda j: -cnt[j])[:24]])
