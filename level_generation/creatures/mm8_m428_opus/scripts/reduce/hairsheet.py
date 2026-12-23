"""hairsheet.py <old run> <new run> <out.png>: run and walk from behind (hairfilm.py), old and new side by side: LOD1 at 900 px (hair cut out), LOD1 at 550 and LOD2 at 220 enlarged; the small ones once at the real size."""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
F = Path(__file__).resolve().parents[2] / 'work/reduce/film'; a, b, out = sys.argv[1:4]; V = [f'r{i}' for i in range(6)] + [f'w{i}' for i in range(4)]; W, H = 190, 260; S = Image.new('RGB', (2 * W * 5 + 40, 2 * (3 * H + 60) + 20), (20, 20, 22)); d = ImageDraw.Draw(S)
def cut(run, v, px, l):
    m = np.asarray(Image.open(F / run / f'{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); g = np.abs(m - m[2, 2]).sum(2) > 24; ys, xs = np.nonzero(g); top, h = ys.min(), np.ptp(ys); n = ys < top + h * .45; x = int(np.median(xs[n])); hh = int(h * .5); ww = int(hh * W / H); return Image.open(F / run / f'{v}_{px}_L{l}.png').convert('RGB').crop((x - ww // 2, top - 4, x + ww // 2, top - 4 + hh)).resize((W - 4, H - 4), 0 if px < 900 else 1)
for i, v in enumerate(V):
    X, Y = (i % 5) * (2 * W + 10), (i // 5) * (3 * H + 70); d.text((X + 4, Y + 2), f'{v}: old | new; LOD1 900 px, LOD1 550 px, LOD2 220 px', fill='white')
    for r, (px, l) in enumerate(((900, 1), (550, 1), (220, 2))):
        for k, run in enumerate((a, b)): S.paste(cut(run, v, px, l), (X + k * W, Y + 16 + r * H))
S.save(out); print(S.size)
