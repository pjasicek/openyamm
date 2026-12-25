"""switch_sheet.py <out.png> <tag> [view,...]: both levels at each switch (same frozen pose, same camera, the largest size at which the switch happens), old above new: LOD0|LOD1 at 550 px, LOD1|LOD2 at 220, LOD2|LOD3 at 88; every picture brought to one height"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, tag, *v = sys.argv[1:]; V = v[0].split(',') if v else ['sf', 'rn', 'ab']; H = 560; o = Image.new('RGB', (3000, 2 * len(V) * (H + 18)), (24, 24, 27)); wmax = 0
for r, (v, t) in enumerate((v, t) for v in V for t in ('old', tag)):
    x = 0
    for px, a, b in ((550, 0, 1), (220, 1, 2), (88, 2, 3)):
        m = np.asarray(Image.open(D / f'old/{v}_{px}_L{a}_m.png').convert('RGB')).astype(int); q = m.reshape(-1, 3); q = q[q.max(1) > 0]; on = (np.abs(m - np.median(np.r_[q[:3000], q[-3000:]], 0)).max(2) > 12) & (m.max(2) > 0); on &= np.abs(np.arange(m.shape[1]) - m.shape[1] / 2) < px * .36; Y, X = np.where(on); c = (X.min() - 3, Y.min() - 3, X.max() + 4, Y.max() + 4)
        for l in (a, b):
            i = Image.open(D / f'{t}/{v}_{px}_L{l}.png').convert('RGB').crop(c); i = i.resize((round(i.width * H / i.height), H), Image.LANCZOS); o.paste(i, (x, r * (H + 18) + 16)); ImageDraw.Draw(o).text((x + 3, r * (H + 18) + 2), f'{t} {v} LOD{l} at {px} px', fill='yellow'); x += i.width + 4
        x += 22
    wmax = max(wmax, x)
o.crop((0, 0, wmax, o.height)).save(out); print(out)
