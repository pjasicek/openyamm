"""motion_sheet.py <out.png> <level> <px> <letters: w r a d> <zoom>: frames of old_m above final_m"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, l, px, k, z = sys.argv[1:]; z = float(z); n = sorted(p.name.split('_')[0] for p in (D / 'old_m').glob(f'{k}[0-9][0-9]_{px}_L{l}.png')); R = {t: [] for t in ('old_m', 'final_m')}
for v in n:
    m = np.asarray(Image.open(D / f'old_m/{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); q = m.reshape(-1, 3); q = q[q.max(1) > 0]; on = (np.abs(m - np.median(np.r_[q[:3000], q[-3000:]], 0)).max(2) > 12) & (m.max(2) > 0); on &= np.abs(np.arange(m.shape[1]) - m.shape[1] / 2) < int(px) * .4; Y, X = np.where(on); c = (X.min() - 3, Y.min() - 3, X.max() + 4, Y.max() + 4)
    for t in R: i = Image.open(D / f'{t}/{v}_{px}_L{l}.png').convert('RGB').crop(c); R[t].append((v, i.resize((round(i.width * z), round(i.height * z)), Image.LANCZOS)))
W = sum(i.width + 4 for _, i in R['old_m']); H = max(i.height for _, i in R['old_m']) + 16; o = Image.new('RGB', (W, 2 * H), (24, 24, 27))
for r, t in enumerate(R):
    x = 0
    for v, i in R[t]: o.paste(i, (x, r * H + 14)); ImageDraw.Draw(o).text((x + 2, r * H + 1), f'{t[:-2]} {v}', fill='yellow'); x += i.width + 4
o.save(out); print(out, o.size)
