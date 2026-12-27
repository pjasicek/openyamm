"""pair.py <level> <k> <out.png> <view,...> <tag> <tag>...: rows of views, one column per tag, cut to the figure, enlarged k times (nearest none: Lanczos); k=1 is the shown size. A tag may be tag@level."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; l, k, out, vs, *tags = sys.argv[1:]; l = int(l); k = float(k); px = {1: 550, 2: 220, 3: 88, 0: 1000}[l]; pd = {1: 825, 2: 330, 3: 132, 0: 1000}[l]; rows = []
for v in vs.split(','):
    box = None; v, *cut = v.split(':'); p = pd if v == 'dd' else px; ims = []
    for t in tags:
        t, _, q = t.partition('@'); q = q or l; f = D / t / f'{v}_{p}_L{q}.png'; ims.append(Image.open(f).convert('RGB')); m = np.asarray(Image.open(str(f)[:-4] + '_m.png').convert('RGB')).astype(int); z = m.reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); a = np.argwhere((abs(m - bg).max(2) > 12) & (m.max(2) > 0)); b = (*(a.min(0) - 4), *(a.max(0) + 5)); box = b if box is None else (min(b[0], box[0]), min(b[1], box[1]), max(b[2], box[2]), max(b[3], box[3]))
    y0, x0, y1, x1 = box
    if cut: a, b, c, d = map(float, cut[0].split('/')); w, h = x1 - x0, y1 - y0; x0, x1, y0, y1 = x0 + a * w, x0 + c * w, y0 + b * h, y0 + d * h
    r = [i.crop((int(x0), int(y0), int(x1), int(y1))) for i in ims]; r = [i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS) for i in r]; o = Image.new('RGB', (sum(i.width + 4 for i in r), r[0].height), (40, 40, 40)); [o.paste(i, (n * (i.width + 4), 0)) for n, i in enumerate(r)]; ImageDraw.Draw(o).text((3, 3), f'{v} ' + ' | '.join(tags), fill='yellow'); rows.append(o)
W = 1950; x = y = h = 0; at = []
for o in rows:
    if x and x + o.width > W: x = 0; y += h + 5; h = 0
    at.append((o, x, y)); x += o.width + 8; h = max(h, o.height)
s = Image.new('RGB', (max(a[1] + a[0].width for a in at), y + h)); [s.paste(o, (a, b)) for o, a, b in at]; s.save(out); print(out, s.size)
