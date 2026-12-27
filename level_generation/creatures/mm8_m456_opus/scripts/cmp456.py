"""cmp456.py out.png turnaround.png [turnaround.png ...]: sprite | model(s) at equal height, front, side and back (after the lead's comparison), with the measures of the STOP B review: heights and widths over the figure's height,
the gold armhole rims (front, at .24 of the height) and the face, read from the pictures' colours. The turnarounds are stop_b.sh's (front, three-quarter, side, back, other side)."""
from pathlib import Path
import sys
from PIL import Image
import numpy as np
R = Path(__file__).resolve().parents[1] / 'review'; OUT, *TN = sys.argv[1:]; s = Image.open(R / 'lead_native/m456_stand.png').convert('RGB'); f = s.width / 2576; HH = 1200
def cut(im, box):
    c = im.crop(box); a = np.asarray(c).astype(int); m = abs(a - a[2, 2]).sum(2) > 40; ys = np.where(m.sum(1) > 3)[0]; xs = np.where(m.sum(0) > 3)[0]; c = c.crop((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)); return c.resize((int(c.width * HH / c.height), HH), Image.LANCZOS)
sb = [(int(60 * f), 0, int(450 * f), s.height), (int(1050 * f), 0, int(1530 * f), s.height), (int(2120 * f), 0, int(2510 * f), s.height)]; im = []
for v, k in enumerate((0, 2, 3)):
    im.append(cut(s, sb[v]))
    for t in TN: t = Image.open(t).convert('RGB'); W = t.width / 5; im.append(cut(t, (int(W * k) + 5, 5, int(W * (k + 1)) - 5, int(min(t.height, W)) - 5)))
o = Image.new('RGB', (sum(x.width + 20 for x in im) + 20, HH + 40), (90, 95, 105)); x = 20
for c in im: o.paste(c, (x, 20)); x += c.width + 20
o.save(OUT); print(o.size)
