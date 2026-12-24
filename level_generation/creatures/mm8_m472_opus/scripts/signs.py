"""The signs of the robe, drawn once as large grey pictures (1 = thread) after the native sprite: crescent, ankh, mask, star, infinity, ringed planet, pentagram in a ring, skull, arrow over a bowl, cross star, hook, dot ring, dot.
signs() -> {name: (picture 512 x 512, width in metres at size 1)}; sheet: python3 signs.py out.png"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
S = 1536
def canvas(): im = Image.new('L', (S, S), 0); return im, ImageDraw.Draw(im)
def P_(x, y): return (S / 2 + x * S / 2, S / 2 - y * S / 2)      # -1..1, y up
def disc(d, x, y, rx, ry=None, f=255): ry = ry or rx; a, b = P_(x - rx, y + ry), P_(x + rx, y - ry); d.ellipse([*a, *b], fill=f)
def poly(d, pts, f=255): d.polygon([P_(*p) for p in pts], fill=f)
def stroke(d, pts, w, f=255):
    q = [P_(*p) for p in pts]; d.line(q, fill=f, width=int(w * S / 2), joint='curve'); r = w / 2
    for p in (pts[0], pts[-1]): disc(d, *p, r, f=f)
def star(n, r0, r1, rot=90): return [(math.cos(math.radians(rot + 180 * k / n)) * (r0 if k % 2 == 0 else r1), math.sin(math.radians(rot + 180 * k / n)) * (r0 if k % 2 == 0 else r1)) for k in range(2 * n)]
def crescent(): im, d = canvas(); disc(d, 0, 0, .9); disc(d, .42, .16, .78, f=0); return im
def ankh():
    im, d = canvas(); disc(d, 0, .52, .36, .42); disc(d, 0, .52, .18, .24, 0); poly(d, [(-.09, .16), (.09, .16), (.16, -.94), (-.16, -.94)]); poly(d, [(-.62, .20), (-.62, -.08), (0, .00), (.62, -.08), (.62, .20), (0, .13)]); return im
def mask():
    im, d = canvas(); disc(d, 0, 0, .66, .94)
    for k in (1, -1): poly(d, [(k * .10, .14), (k * .20, .36), (k * .46, .40), (k * .50, .22), (k * .30, .12)], 0); stroke(d, [(k * .08, .60), (k * .30, .66), (k * .50, .56)], .07, 0)
    poly(d, [(0, .26), (.11, -.12), (-.11, -.12)], 0); poly(d, [(-.36, -.34), (0, -.26), (.36, -.34), (.20, -.56), (0, -.62), (-.20, -.56)], 0); poly(d, [(-.26, -.38), (0, -.34), (.26, -.38), (0, -.44)]); return im
def star5(): im, d = canvas(); poly(d, star(5, .95, .40)); return im
def cross(): im, d = canvas(); poly(d, star(4, .95, .27)); disc(d, 0, 0, .10, f=0); return im
def infinity():
    im, d = canvas(); t = np.linspace(0, 2 * math.pi, 240); x = .80 * np.cos(t) / (1 + np.sin(t) ** 2); y = 1.05 * np.sin(t) * np.cos(t) / (1 + np.sin(t) ** 2)
    for a, b in zip(x, y): disc(d, a, b, .125)
    return im
def planet():
    im, d = canvas(); t = np.linspace(0, 2 * math.pi, 200); rx = lambda k: [(math.cos(a) * .92 * k, math.sin(a) * .30 * k + math.cos(a) * .16) for a in t]; q = rx(1); poly(d, q); poly(d, rx(.80), 0); disc(d, 0, 0, .50); front = [p for p, a in zip(q, t) if math.pi < a < 2 * math.pi]; back = [(math.cos(a) * .92 * .80, math.sin(a) * .30 * .80 + math.cos(a) * .16) for a in t[::-1] if math.pi < a < 2 * math.pi]
    stroke(d, [(-.52, .02 - .09), *[(x, y * .62 + .10) for x, y in front if abs(x) < .46], (.52, .10)], .06, 0); stroke(d, [(-.40, .26), (-.1, .20), (.36, .30)], .06, 0); stroke(d, [(-.34, -.30), (0, -.34), (.34, -.26)], .05, 0); return im
def pentagram():
    im, d = canvas(); disc(d, 0, 0, .94); disc(d, 0, 0, .74, f=0); q = [(math.cos(math.radians(90 + 144 * k)) * .84, math.sin(math.radians(90 + 144 * k)) * .84) for k in range(6)]
    for a, b in zip(q, q[1:]): stroke(d, [a, b], .16)
    return im
def skull():
    im, d = canvas(); disc(d, 0, .22, .70, .68); poly(d, [(-.44, -.20), (.44, -.20), (.38, -.86), (-.38, -.86)])
    for k in (1, -1): disc(d, k * .29, .12, .20, .22, 0); stroke(d, [(k * .14, -.62), (k * .14, -.90)], .055, 0)
    poly(d, [(0, -.08), (.10, -.30), (-.10, -.30)], 0); stroke(d, [(0, -.60), (0, -.90)], .055, 0); stroke(d, [(-.30, -.58), (.30, -.58)], .05, 0); return im
def arrow():
    im, d = canvas(); stroke(d, [(0, -.30), (0, .62)], .15); poly(d, [(0, .98), (.34, .50), (.0, .62), (-.34, .50)]); a = np.linspace(math.pi * 1.02, math.pi * 1.98, 40); stroke(d, [(math.cos(x) * .52, -.30 + math.sin(x) * .50) for x in a], .17); disc(d, -.55, -.22, .15); disc(d, .55, -.22, .15); disc(d, 0, -.38, .15); return im
def hook():
    im, d = canvas(); a = np.linspace(-1.9, 2.4, 60); stroke(d, [(math.cos(x) * .40 * (1 - .10 * k / 60), .30 + math.sin(x) * .44) for k, x in enumerate(a)], .20); stroke(d, [(-.13, -.12), (.10, -.52), (.00, -.86)], .20); disc(d, 0, -.86, .13); return im
def ring(): im, d = canvas(); disc(d, 0, 0, .85); disc(d, 0, 0, .52, f=0); disc(d, 0, 0, .22); return im
def dot(): im, d = canvas(); disc(d, 0, 0, .85); return im
KIND = dict(crescent=crescent, ankh=ankh, mask=mask, star=star5, cross=cross, infinity=infinity, planet=planet, pentagram=pentagram, skull=skull, arrow=arrow, hook=hook, ring=ring, dot=dot)
def signs(): return {k: np.asarray(f().resize((512, 512), Image.BOX), 'f4') / 255 for k, f in KIND.items()}
if __name__ == '__main__': s = signs(); Image.fromarray((np.concatenate([np.concatenate(list(s.values())[a:a + 7] + [np.zeros((512, 512), 'f4')] * max(0, a + 7 - len(s)), 1) for a in (0, 7)]) * 255).astype('u1')).resize((1792, 512)).save(sys.argv[1])
