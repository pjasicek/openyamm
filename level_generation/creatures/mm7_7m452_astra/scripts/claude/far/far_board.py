"""far_board.py <glb> <bill glb> <out.png> [look 0-8] [views]: the four levels in the same poses, large and at the size at which the game shows them; `views`: each far level beside LOD0 from five sides"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tex')]
a_ = sys.argv[1:]; sys.argv = [sys.argv[0], 'none']
from stop_b import *
A, B, OUTF = a_[:3]; LOOK = int(a_[3]) if len(a_) > 3 else 7
def fig(l): g = Fig(A, B, 'Sword'); g.g.level = g.p.level = l; return g
POSE = [('Standing', 0, -30, .98, 2.1), ('Standing', 0, 180, .98, 2.1), ('Jog', .17, 40, .98, 2.1), ('Attack', .8, -60, .95, 2.4), ('Hit', .2, 10, .98, 2.1), ('Dead', 0, 50, .2, 2.4)]; PX = (640, 330, 130, 64); rows_ = []
for l in range(4):
    g = fig(l); r = []
    for c, t, a, y, h in POSE: v = [0, -.5 if c == 'Attack' else 0, y]; r.append(lab(g.view(c, t, az=a, el=30 if c == 'Dead' else 6, at=v, size=h, w=380, h=420, look=LOOK, ss=2), f'LOD{l} {c} {t}'))
    s = PX[l]; im = Image.new('RGB', (380, 420), (74, 80, 88)); x = g.view('Standing', 0, az=-30, el=6, at=[0, 0, .98], size=2.1, w=int(s * .8), h=s, look=LOOK, ss=4); x = x.crop((0, 0, min(380, x.width), min(420, x.height))) if l else x.resize((336, 420)); im.paste(x, ((380 - x.width) // 2, (420 - x.height) // 2)); r.append(lab(im, f'LOD{l} at {s} px')); rows_.append(r)
grid(rows_, OUTF)
