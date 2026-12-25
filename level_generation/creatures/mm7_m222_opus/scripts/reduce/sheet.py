"""sheet.py <tag> <level> <views> <out.png> [scale] [old tag]: per view old | new cut to the figure, at the shown size and enlarged"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
tag, l, vs, out = sys.argv[1:5]; l = int(l); k = int(sys.argv[5]) if len(sys.argv) > 5 else 3; old = sys.argv[6] if len(sys.argv) > 6 else 'old'; V = CH['mm7_m222']['views']; D = Path(CH['mm7_m222']['dir']) / 'work/reduce/film'; T = []
for v in vs.split(','):
    px = {1: (550, 825), 2: (220, 330), 3: (88, 132), 0: (1000, 1000)}[l][V[v][3]]; r = []; box = None
    for t in (old, tag):
        m = np.asarray(Image.open(D / t / f'{v}_{px}_L{l}_m.png').convert('RGB')).astype(float); z = m.reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); w = np.argwhere((np.abs(m - bg).max(2) > 12) & (m.max(2) > 0)); b = np.r_[w.min(0) - 3, w.max(0) + 4]; box = b if box is None else np.r_[np.minimum(box[:2], b[:2]), np.maximum(box[2:], b[2:])]
    box = np.maximum(box, 0); im = [Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB').crop((box[1], box[0], box[3], box[2])) for t in (old, tag)]; w, h = im[0].size; small = k > 1; o = Image.new('RGB', (2 * w * k + 6 + (2 * w + 8 if small else 0), h * k + 14), (40, 40, 44)); x = 0
    for q in im * small: o.paste(q, (x, 14)); x += w + 4
    for q in im: o.paste(q.resize((w * k, h * k), Image.LANCZOS), (x, 14)); x += w * k + 4
    ImageDraw.Draw(o).text((2, 1), f'LOD{l} {v}: old | new', fill='yellow'); T.append(o)
W = 2000; W = max(W, max(t.width for t in T)); x = y = rh = 0; pl = []
for t in T:
    if x + t.width > W: x = 0; y += rh + 4; rh = 0
    pl.append((t, x, y)); x += t.width + 6; rh = max(rh, t.height)
o = Image.new('RGB', (W, y + rh), (15, 15, 17)); [o.paste(t, (x, y)) for t, x, y in pl]; o.save(out); print(out, o.size)
