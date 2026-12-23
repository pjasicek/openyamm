"""compare.py <film folder> <old label> [<new label> ...] [sheet=<lod>:<file>[:<label>]]: numbers of test 2 per level, and sheets old | new at the shown size and three times as large.
Per level over all poses and views: mean and 99th-percentile difference (0-255, mean of the channels) inside the joined outline, overlap of the outlines (IoU), worst picture. `label^` is the level above, filmed at the same size."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
F = Path(sys.argv[1]); labels = [a for a in sys.argv[2:] if '=' not in a]; sheets = [a[6:].split(':') for a in sys.argv[2:] if a.startswith('sheet=')]
B = json.loads((F / 'film.json').read_text()); by = {(b['label'], b['tier'], b['lod'], b['pose'], b['view']): b for b in B}; cache = {}
def pic(b):
    if b['shot'] not in cache: cache[b['shot']] = np.asarray(Image.open(F / (b['shot'] + '.png')).convert('RGB')).astype(np.int16)
    return cache[b['shot']]
def boxes(b):
    """One box per figure: between the middles of the gaps, 1.1 times the size high."""
    n = len(b['view']); h = b['size'] * .62; x = b['place']; w = b['half']; out = []
    for i in range(n): l = x[i] - w[i] * 1.6 - 14 if i == 0 else (x[i - 1] + w[i - 1] + x[i] - w[i]) / 2; r = x[i] + w[i] * 1.6 + 14 if i == n - 1 else (x[i] + w[i] + x[i + 1] - w[i + 1]) / 2; out.append((max(0, int(l)), max(0, int(450 - h)), min(1600, int(r)), min(900, int(450 + h))))
    return out
def mask(p, y=0, Y=900, x=0, X=1600): return np.abs(p[y:Y, x:X] - p[8, 8]).max(-1) > 5
def score(a, b):
    r = []
    for (x, y, X, Y), v in zip(boxes(a), a['view']):
        p, q = pic(a)[y:Y, x:X], pic(b)[y:Y, x:X]; m, n = mask(pic(a), y, Y, x, X), mask(pic(b), y, Y, x, X); u = m | n; e = np.abs(p - q).mean(-1)[u]
        r.append((float(e.mean()), float(np.percentile(e, 99)), float((m & n).sum() / max(u.sum(), 1)), f"{a['pose']}/{v}", int(u.sum()), int(m.sum()), int(n.sum())))
    return r
def table():
    for lod in sorted({b['lod'] for b in B}):
        for lab, ref in [(l, labels[0]) for l in labels[1:]] + [(l, l + '^') for l in labels if (l + '^') in {b['label'] for b in B}] + [(l, labels[0] + '^') for l in labels[1:] if (labels[0] + '^') in {b['label'] for b in B}]:
            r = [x for k, b in by.items() if k[0] == lab and k[2] == lod and (ref, *k[1:]) in by for x in score(by[(ref, *k[1:])], b)]
            if not r: continue
            w = max(r, key=lambda x: x[0]); v = min(r, key=lambda x: x[2]); a = np.array([x[:3] for x in r])
            print(f"LOD{lod} {lab:12s} against {ref:12s} mean {a[:, 0].mean():6.2f}  p99 {a[:, 1].mean():6.1f}  IoU {a[:, 2].mean():.4f}   worst {w[0]:.1f} {w[3]}, IoU {v[2]:.3f} {v[3]}   area {sum(x[6] for x in r) / sum(x[5] for x in r):.4f}")
table()
for s in sheets:
    lod, out = int(s[0]), s[1]; pair = [s[5] if len(s) > 5 else labels[0], s[2] if len(s) > 2 and s[2] else labels[1]]; rows = []; zoom = int(s[3]) if len(s) > 3 else 3
    for k, b in by.items():
        if k[0] != pair[0] or k[2] != lod or (pair[1], *k[1:]) not in by: continue
        c = by[(pair[1], *k[1:])]
        for (x, y, X, Y), v in zip(boxes(b), b['view']):
            u = mask(pic(b), y, Y, x, X) | mask(pic(c), y, Y, x, X); i, j = np.nonzero(u); t, l, bt, rt = max(0, i.min() - 4), max(0, j.min() - 4), i.max() + 5, j.max() + 5
            rows.append((f"{b['pose']}/{v} T{b['tier']}", *[Image.fromarray(pic(q)[y:Y, x:X][t:bt, l:rt].astype(np.uint8)) for q in (b, c)]))
    cells = []
    for name, p, q in rows:
        P, Q = [i.resize((i.width * zoom, i.height * zoom), Image.LANCZOS) if zoom > 1 else i for i in (p, q)]; W = P.width * 2 + 6 + (p.width * 2 + 12 if zoom > 1 else 0); C = Image.new('RGB', (W, P.height + 14), (30, 30, 34)); D = ImageDraw.Draw(C); D.text((2, 1), name + '  old | new', fill=(255, 255, 255)); x = 0
        if zoom > 1: C.paste(p, (0, 14)); C.paste(q, (p.width + 4, 14)); x = p.width * 2 + 12
        C.paste(P, (x, 14)); C.paste(Q, (x + P.width + 4, 14)); cells.append(C)
    width = int(s[4]) if len(s) > 4 else 2400; lines, line, x = [], [], 0
    for c in cells:
        if line and x + c.width > width: lines.append(line); line, x = [], 0
        line.append(c); x += c.width + 10
    lines.append(line); S = Image.new('RGB', (max(sum(c.width + 10 for c in l) for l in lines), sum(max(c.height for c in l) + 8 for l in lines)), (12, 12, 14)); y = 0
    for l in lines:
        x = 0
        for c in l: S.paste(c, (x, y)); x += c.width + 10
        y += max(c.height for c in l) + 8
    S.save(out); print('sheet', out, S.size)
