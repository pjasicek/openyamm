"""zoom.py <out.png> <scale> <tag,tag> <view_px_Ln:x0,y0,x1,y1 (0..1 of the picture)>...: cut-outs of film pictures, the tags side by side"""
import sys; from pathlib import Path; from PIL import Image
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, k, tags = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','); T = []
for a in sys.argv[4:]:
    n, b = a.split(':'); b = [float(x) for x in b.split(',')]; r = []
    for t in tags: im = Image.open(D / t / f'{n}.png').convert('RGB'); w, h = im.size; r.append(im.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))); r[-1] = r[-1].resize((r[-1].width * k, r[-1].height * k), 0)
    q = Image.new('RGB', (sum(x.width + 4 for x in r), r[0].height)); x = 0
    for i in r: q.paste(i, (x, 0)); x += i.width + 4
    T.append(q)
W = 1900; rows = [[]]; x = 0
for q in T:
    if x + q.width > W and rows[-1]: rows.append([]); x = 0
    rows[-1].append(q); x += q.width + 10
o = Image.new('RGB', (max(sum(q.width + 10 for q in r) for r in rows), sum(max(q.height for q in r) + 10 for r in rows)), (30, 30, 60)); y = 0
for r in rows:
    x = 0
    for q in r: o.paste(q, (x, y)); x += q.width + 10
    y += max(q.height for q in r) + 10
o.save(out); print(out, o.size)
