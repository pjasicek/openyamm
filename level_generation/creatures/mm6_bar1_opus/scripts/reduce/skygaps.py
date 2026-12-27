"""skygaps.py <out prefix> <old tag> <new tag>: walk and run from the game (VIEWS=sky, films with LOD0 at the same size): background seen inside LOD0's outline (2 px off its rim), in px per picture; sheet on a bright ground, gaps magenta and ringed"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import binary_erosion, label
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, *tags = sys.argv[1:]; VS = [a + str(i) for a in 'wjs' for i in range(4)]
def bare(t, v, px, l):
    i = np.asarray(Image.open(D / t / f'{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); c = np.median(np.concatenate([i[:6].reshape(-1, 3), i[-6:].reshape(-1, 3)]), axis=0); return i, np.abs(i - c).max(2) <= 3
for l, px in ((1, 550), (2, 440), (3, 330)):
    rows = []
    for t in tags:
        row = []; n = {}
        for v in VS:
            _, b0 = bare(t, v, px, 0); i, b = bare(t, v, px, l); g = binary_erosion(~b0, iterations=2) & b; lb, k = label(g); big = max(np.bincount(lb.ravel())[1:], default=0); n[v] = (int(g.sum()), int(big)); o = i.copy(); o[b] = (225, 240, 255); o[g] = (255, 0, 255); im = Image.fromarray(o.astype('u1')); d = ImageDraw.Draw(im)
            for q in range(1, k + 1):
                ys, xs = np.where(lb == q)
                if len(ys) >= 4: d.ellipse([xs.min() - 9, ys.min() - 9, xs.max() + 9, ys.max() + 9], outline=(255, 0, 0))
            w, h = im.size; c = im.crop((int(w * .22), int(h * .14), int(w * .78), int(h * .86))); ImageDraw.Draw(c).text((4, 4), f'{v} {t} LOD{l}: {g.sum()} px, largest {big}', fill=(160, 0, 0)); row.append(c)
        print(f'LOD{l} at {px} px', t, 'sum', sum(x for x, _ in n.values()), 'largest', max(y for _, y in n.values()), n); rows.append(row)
    w, h = rows[0][0].size; s = Image.new('RGB', (w * 6, h * 4)); [s.paste(c, (w * (j % 6), h * (2 * (j // 6) + r))) for r, row in enumerate(rows) for j, c in enumerate(row)]; s.save(f'{out}_L{l}.png')
