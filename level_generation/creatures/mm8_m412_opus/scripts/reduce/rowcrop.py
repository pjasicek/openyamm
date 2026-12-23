"""rowcrop.py <out.png> <level> <tag,tag,...> <pose_view,...> <x0,y0,x1,y1 as shares of the figure's box> <zoom> [kind m|s|u]: the same cut of the same game pictures, one row per picture, one column per run (first column u = LOD above)"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; B = P / 'work/reduce/bench'; out, L, tags, shots, box, z = sys.argv[1:7]; kind = sys.argv[7] if len(sys.argv) > 7 else 's'; box = [float(x) for x in box.split(',')]; z = int(z); rows = []; tags = tags.split(',')
for s in shots.split(','):
    q = s.split('_')[0].split('-')[0]; bg = np.asarray(Image.open(B / tags[0] / f'bg_{L}_{q}.png').convert('RGB')).astype(int); m = np.abs(np.asarray(Image.open(B / tags[0] / f'm_{L}_{s}.png').convert('RGB')).astype(int) - bg).max(2) > 12; k = int({'0': 450, '1': 341, '2': 136, '3': 55}[L] * (1.5 if q == 'dead' and L != '0' else 1)); ym, xm = m.shape[0] // 2, m.shape[1] // 2; m[:max(0, ym - k)] = m[ym + k:] = False; m[:, :max(0, xm - k)] = m[:, xm + k:] = False; ys, xs = np.flatnonzero(m.sum(1) > 1), np.flatnonzero(m.sum(0) > 1); x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]; w, h = x1 - x0, y1 - y0; c = [int(x0 + box[0] * w), int(y0 + box[1] * h), int(x0 + box[2] * w), int(y0 + box[3] * h)]
    r = [(('LOD above', B / tags[0] / f'u_{L}_{s}.png'))] + [(t, B / t / f'{kind}_{L}_{s}.png') for t in tags]; im = []
    for t, f in r: i = Image.open(f).convert('RGB').crop(c); i = i.resize((i.width * z, i.height * z), 0 if z > 3 else 1); ImageDraw.Draw(i).text((3, 3), f'{t} {s}', fill=(255, 255, 0)); im.append(i)
    rows.append(im)
W = Image.new('RGB', (max(sum(i.width + 4 for i in r) for r in rows), sum(r[0].height + 4 for r in rows))); y = 0
for r in rows:
    x = 0
    for i in r: W.paste(i, (x, y)); x += i.width + 4
    y += r[0].height + 4
W.save(out); print(out, W.size)
