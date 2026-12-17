"""Grid from a clay_frames .list file: rows = items, columns = views, labelled. Args: <list> <out png> [scale]"""
import sys
from PIL import Image, ImageDraw
rows = [l.split('\t') for l in open(sys.argv[1]).read().splitlines() if l.strip()]
sc = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
ims = [[Image.open(p).convert('RGB') for p in r[1:]] for r in rows]
w, h = ims[0][0].size; w, h = int(w * sc), int(h * sc)
ncol = max(len(r) for r in ims)
# lay out items across columns: each item is a block of its views
per = max(1, int(sys.argv[4]) if len(sys.argv) > 4 else 1)
blocks = len(rows)
cols = per
rws = (blocks + cols - 1) // cols
G = Image.new('RGB', (cols * ncol * w, rws * h), (30, 30, 30)); d = ImageDraw.Draw(G)
for k, (r, im) in enumerate(zip(rows, ims)):
    bx, by = (k % cols) * ncol * w, (k // cols) * h
    for j, x in enumerate(im):
        G.paste(x.resize((w, h)), (bx + j * w, by))
    d.text((bx + 4, by + 4), r[0], fill=(255, 255, 0))
G.save(sys.argv[2]); print('GRID', sys.argv[2], G.size)
