"""cmp.py <char> <old tag> <new tag> <level> [sheet.png]: numbers and sheet of one level, old against new, at the shown size; and each against the level above (the switch). Colour differences 0 to 255, mean over RGB, inside both outlines."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
char, a, b, l = sys.argv[1:5]; l = int(l); D = Path(CH[char]['dir']) / 'work/reduce/film'; px, pd = {0: (1000, 1000), 1: (550, 825), 2: (220, 330), 3: (88, 132)}[l]; V = CH[char]['views']
def load(t, v, k): p = pd if V[v][3] else px; q = [np.asarray(Image.open(D / t / f'{v}_{p}_L{k}{s}.png').convert('RGB')).astype(float) for s in ('', '_m')]; m = q[1]; z = m.reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); mid = np.abs(np.arange(m.shape[1]) - m.shape[1] / 2) < p / 2 * (1 if p == pd != px else .72); return q[0], (np.abs(m - bg).max(2) > 12) & (m.max(2) > 0) & mid, m      # the neighbours in the row do not count
def diff(x, y):
    u = x[1] | y[1]; d = np.abs(x[0] - y[0]).mean(2)[u]; return d.mean(), np.percentile(d, 99), 100 * (x[1] & y[1]).sum() / max(u.sum(), 1)
rows = []; pics = []
for v in V:
    if not (D / b / f'{v}_{pd if V[v][3] else px}_L{l}.png').exists(): continue
    A, B = load(a, v, l), load(b, v, l); r = [v, *diff(A, B)]
    if l: r += [*diff(load(a, v, l - 1), A), *diff(load(b if (D / b / f'{v}_{pd if V[v][3] else px}_L{l - 1}.png').exists() else a, v, l - 1), B)]
    rows.append(r); pics.append((v, A, B))
print(f'LOD{l} {a} -> {b}'); print('view    old/new: mean  p99   IoU |  step above old: mean p99 IoU | new: mean p99 IoU')
for r in rows + [['mean', *np.mean([r[1:] for r in rows], 0)]]: print('%-5s' % r[0], ' '.join('%6.1f' % x for x in r[1:]))
if len(sys.argv) > 5:
    k = 1 if l < 2 else 3; cr = []
    for v, A, B in pics:
        u = np.argwhere(A[1] | B[1]); (y0, x0), (y1, x1) = u.min(0) - 4, u.max(0) + 5; y0, x0 = max(y0, 0), max(x0, 0); cr.append((v, [Image.fromarray(q[0][y0:y1, x0:x1].astype('u1')) for q in (A, B)]))
    big = 3 if l > 1 else 2 if l == 1 else 1; tiles = []
    for v, (p, q) in cr:
        w, h = p.size; t = Image.new('RGB', (2 * w * big + 6 + 2 * w + 12, h * big + 16), (40, 40, 44)); t.paste(p, (0, 16)); t.paste(q, (w + 4, 16)); [t.paste(z.resize((w * big, h * big), Image.LANCZOS), (2 * w + 12 + i * (w * big + 4), 16)) for i, z in enumerate((p, q))] if big > 1 else None; ImageDraw.Draw(t).text((2, 2), f'{v}: old | new', fill='white'); tiles.append(t)
    W = max(max(t.width for t in tiles), 2000); x = y = rowh = 0; place = []
    for t in tiles:
        if x + t.width > W: x = 0; y += rowh + 6; rowh = 0
        place.append((t, x, y)); x += t.width + 8; rowh = max(rowh, t.height)
    o = Image.new('RGB', (W, y + rowh), (20, 20, 22)); [o.paste(t, (x, y)) for t, x, y in place]; o.save(sys.argv[5]); print('sheet', sys.argv[5], o.size)
