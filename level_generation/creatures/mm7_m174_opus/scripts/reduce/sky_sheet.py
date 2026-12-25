"""sky_sheet.py <level> <px> <zoom>: walk and run from four sides (MOTION=sky film.py -> film/old_s, film/final_s), the figure alone on the empty scene, the background made white: every hole is white inside the figure. Counts the background pixels closed in by the figure (openings between arm and body are among them, so old is the measure) and sets old above new, those pixels magenta-ringed in the second picture"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw; from scipy import ndimage as nd
D = Path(__file__).resolve().parents[2] / 'work/reduce'; l, px, z = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); V = sorted(p.name.split('_')[0] for p in (D / 'film/old_s').glob(f'*_{px}_L{l}_m.png')); rows = {t: [] for t in ('old_s', 'final_s')}; tot = {}
def read(t, v):
    m = np.asarray(Image.open(D / f'film/{t}/{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); q = m.reshape(-1, 3); q = q[q.max(1) > 0]; b = np.median(np.r_[q[:3000], q[-3000:]], 0) if len(q) else np.zeros(3); on = np.abs(m - b).max(2) > 12; on &= m.max(2) > 0; on &= np.abs(np.arange(m.shape[1]) - m.shape[1] / 2) < px * .4; c, n = nd.label(~on); e = np.unique(np.r_[c[0], c[-1], c[:, 0], c[:, -1]]); inn = ~on & ~np.isin(c, e); return m, on, inn
for v in V:
    A = {t: read(t, v) for t in rows}; Y, X = np.where(A['old_s'][1]); c = (slice(max(Y.min() - 3, 0), Y.max() + 4), slice(max(X.min() - 3, 0), X.max() + 4))
    for t, (m, on, inn) in A.items(): p = np.where(on[..., None], m, 255).astype('u1'); p[inn] = (255, 0, 255); i = Image.fromarray(p[c]); rows[t].append((v, i.resize((round(i.width * z), round(i.height * z)), Image.NEAREST), int(inn.sum()))); tot[t] = tot.get(t, 0) + int(inn.sum())
print(f'LOD{l}: background pixels closed in by the figure', tot, 'views where new has more by over 3:', [(a[0], a[2], b[2]) for a, b in zip(*rows.values()) if b[2] > a[2] + 3])
W = 0; H = max(i.height for _, i, _ in rows['old_s']) + 16; half = (len(V) + 1) // 2; o = Image.new('RGB', (6000, 4 * H), (24, 24, 27))
for k, v in enumerate(V):
    if k % half == 0: x = 0
    for r, t in enumerate(rows): _, i, n = rows[t][k]; o.paste(i, (x, (k // half * 2 + r) * H + 14)); ImageDraw.Draw(o).text((x + 2, (k // half * 2 + r) * H + 1), f'{t[:-2]} {v} {n}', fill='yellow')
    x += rows['old_s'][k][1].width + 5; W = max(W, x)
o.crop((0, 0, W, 4 * H)).save(D / f'sheets/sky_L{l}.png'); print(D / f'sheets/sky_L{l}.png')
