"""All native frames on sheets, and measuring grids (one line per 10 px, numbers = native pixels) -> review/stop0/native_*.png."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np, re, collections
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm8_m628/native'; O = P / 'review/stop0'
def load(n):
    im = Image.open(N / f'{n}.png').convert('RGBA'); a = np.array(im); return a
def box(a): y, x = np.where(a[..., 3] > 0); return x.min(), y.min(), x.max() + 1, y.max() + 1
G = collections.defaultdict(list)
for f in sorted(N.glob('m628*.png')):
    if len(f.stem) == 7: G[f.stem[4]].append(f.stem)
if __name__ == '__main__':
    a = load('m628sa0'); print(a.shape, 'alpha', np.unique(a[..., 3])[:4], {k: len(v) for k, v in G.items()})
    for k, v in G.items():
        c = [Image.fromarray(load(n)).crop(box(load(n))) for n in v]; c = [x.resize((x.width * 2, x.height * 2), 0) for x in c]; views = sorted({n[-1] for n in v}); fr = sorted({n[5] for n in v}); w, h = max(x.width for x in c) + 8, max(x.height for x in c) + 8
        S = Image.new('RGB', (w * len(fr), h * len(views)), (105, 105, 105)); d = ImageDraw.Draw(S)
        for n, x in zip(v, c): X, Y = fr.index(n[5]) * w, views.index(n[-1]) * h; S.paste(x, (X + (w - x.width) // 2, Y + h - x.height), x); d.text((X + 3, Y + 2), n, (255, 255, 0))
        S.save(O / f'native_all_{k}.png'); print(k, S.size)
    def grid(n, crop, z, out):
        a = load(n); im = Image.fromarray(a).crop(crop); bg = Image.new('RGB', im.size, (120, 120, 140)); bg.paste(im, (0, 0), im); bg = bg.resize((im.width * z, im.height * z), 0); d = ImageDraw.Draw(bg)
        for x in range(crop[0] // 10 * 10 + 10, crop[2], 10): d.line([((x - crop[0]) * z, 0), ((x - crop[0]) * z, bg.height)], (0, 200, 255) if x % 50 else (255, 0, 255)); d.text(((x - crop[0]) * z + 2, 1), str(x), (255, 255, 0))
        for y in range(crop[1] // 10 * 10 + 10, crop[3], 10): d.line([(0, (y - crop[1]) * z), (bg.width, (y - crop[1]) * z)], (0, 200, 255) if y % 50 else (255, 0, 255)); d.text((1, (y - crop[1]) * z + 1), str(y), (255, 255, 0))
        bg.save(O / out); print(out, bg.size)
    for n in ('m628sa0', 'm628sa2', 'm628af2', 'm628sa4'): print(n, box(load(n)))
    for n in ('m628sa0', 'm628sa2'):
        b = box(load(n)); m = (b[1] + b[3]) // 2; p = lambda c: (max(c[0] - 4, 0), max(c[1] - 4, 0), min(c[2] + 4, 256), min(c[3] + 4, 256)); grid(n, p((b[0], b[1], b[2], m)), 10, f'grid_{n[4:]}_top.png'); grid(n, p((b[0], m, b[2], b[3])), 10, f'grid_{n[4:]}_low.png')
    b = box(load('m628af2')); grid('m628af2', b, 7, 'grid_af2.png')
