"""Silhouettes at game distance (tip 6): silhouette.py <strip.png> <columns> <rows> <out.png>: every cell of a strip as a black shape, the standing figure 200 and 96 px high, plus the 96 px cells enlarged three times."""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; im = Image.open(P / sys.argv[1]).convert('RGB'); nc, nr = int(sys.argv[2]), int(sys.argv[3]); w, h = im.width // nc, im.height // nr; bg = im.getpixel((3, 3)); H = float(sys.argv[5]) if len(sys.argv) > 5 else .87   # share of the cell height that she fills when standing
px = im.load(); m = Image.new('L', im.size, 235); q = m.load()
for y in range(im.height):
    for x in range(im.width):
        if max(abs(a - b) for a, b in zip(px[x, y], bg)) > 14: q[x, y] = 0
out = []
for t in (200, 96): k = t / (h * H); out.append(m.resize((round(im.width * k), round(im.height * k)), Image.BOX))
out.append(out[1].resize((out[1].width * 2, out[1].height * 2), Image.NEAREST)); W = max(o.width for o in out); s = Image.new('L', (W, sum(o.height + 10 for o in out)), 235); y = 0
for o in out: s.paste(o, (0, y)); y += o.height + 10
s.save(P / sys.argv[4]); print('WROTE', s.size)
