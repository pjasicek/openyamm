"""lodsheet.py <tag> <level> <out.jpg> [views] [k=enlarge]: a far level beside LOD0 at the size the game shows it (left pair) and enlarged (right pair), from the films; prints mean and p99 colour difference (0 to 255) inside both outlines and the outline's overlap, of the level against LOD0."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import label, binary_dilation
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
A = [a for a in sys.argv[1:] if '=' not in a]; kw = dict(a.split('=') for a in sys.argv[1:] if '=' in a); tag, l, out = A[0].split(',')[0], int(A[1]), A[2]; more = A[0].split(',')[1:]; V = CH['mm8_ratman']['views']; vs = A[3].split(',') if len(A) > 3 else list(V); D = Path(__file__).resolve().parents[2] / 'work/reduce/film' / tag; px = {1: 550, 2: 220, 3: 88}[l]; k = int(kw.get('k', {1: 1, 2: 3, 3: 5}[l])); k0 = int(kw.get('small', l > 1)); tiles = []; R = []
def load(v, p, q): return [np.asarray(Image.open(D / f'{v}_{p}_L{q}{s}.png').convert('RGB')).astype(float) for s in ('', '_m')]
for v in vs:
    p = px * 3 // 2 if V[v][3] else px; a, b = load(v, p, 0), load(v, p, l); m = []; ex = []
    for t_ in more: D0 = D; D = D.parent / t_; ex.append(load(v, p, l)); D = D0
    for x in (a, b): z = x[1].reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); m.append((np.abs(x[1] - bg).max(2) > 12) & (x[1].max(2) > 0))
    u = m[0] | m[1]; lb = label(binary_dilation(u, iterations=2))[0]; c = np.argwhere(u); q = np.array(u.shape) / 2; n_ = [((np.argwhere(lb == i) - q) ** 2).sum(1).min() - 3 * (lb == i).sum() ** .5 for i in range(1, lb.max() + 1)]; one = lb == 1 + int(np.argmin(n_)); m = [x & one for x in m]; u = u & one      # this body alone, not its neighbours in the row
    d = np.abs(a[0] - b[0]).mean(2)[u]; R.append((v, d.mean(), np.percentile(d, 99), 100 * (m[0] & m[1]).sum() / u.sum())); e = np.argwhere(u); (y0, x0), (y1, x1) = np.maximum(e.min(0) - 3, 0), e.max(0) + 4; P_ = [Image.fromarray(x[0][y0:y1, x0:x1].astype('u1')) for x in (a, b, *ex)]; w, h = P_[0].size; nn = len(P_); t = Image.new('RGB', ((nn * w + 8) * k0 + nn * (w * k + 4), h * k + 14), (34, 34, 38)); x = 0
    if k0: [t.paste(q, (i * (w + 4), 14)) for i, q in enumerate(P_)]; x = nn * w + 8
    [t.paste(q.resize((w * k, h * k), Image.LANCZOS), (x + i * (w * k + 4), 14)) for i, q in enumerate(P_)]; ImageDraw.Draw(t).text((3, 1), f'{v}: LOD0 | LOD{l} {" | ".join(A[0].split(",")) if more else ""}', fill='white'); tiles.append(t)
W = int(kw.get('w', 2400)); x = y = hh = 0; pl = []
for t in tiles:
    if x + t.width > W and x: x = 0; y += hh + 6; hh = 0
    pl.append((t, x, y)); x += t.width + 10; hh = max(hh, t.height)
o = Image.new('RGB', (max(q[1] + q[0].width for q in pl), y + hh), (16, 16, 18)); [o.paste(t, (x, y)) for t, x, y in pl]; o.save(out, quality=92); print(f'LOD{l} {o.size}', ' '.join('%s %.1f/%.0f/%.1f' % r for r in R), '| mean %.1f %.0f %.1f' % tuple(np.mean([r[1:] for r in R], 0)))
