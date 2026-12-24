"""stop_p2.py <run tag>: the sheets of STOP P2 from review/ingame/<tag>_* (game.sh), work/reduce/film/* (film.py) and work/tmp/cl_*.png (glbfilm.py): review/stopP2_*.png."""
import sys
from pathlib import Path
import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; t = sys.argv[1]; F = P / 'work/reduce/film'; I = lambda f: Image.open(f).convert('RGB'); G = lambda r, f: I(P / f'review/ingame/{t}_{r}/{f}.png')
def fit(d, k, m=14):
    """The figure alone: the picture cut to the outline picture (_m)."""
    im = I(F / d / f'{k}.png'); a = np.asarray(I(F / d / f'{k}_m.png')).astype(int); b = np.abs(a - a[2, 2]).max(2) > 24; y, x = np.nonzero(b); x0, x1, y0, y1 = x.min(), x.max(), y.min(), y.max(); return im.crop((max(0, int(x0 - m)), max(0, int(y0 - m)), min(im.width, int(x1 + m)), min(im.height, int(y1 + m))))
def row(c, H, text=()):
    r = [x.resize((round(x.width * H / x.height), H), Image.LANCZOS) for x in c]; o = Image.new('RGB', (sum(x.width + 6 for x in r), H), (20, 20, 20)); x0 = 0
    for i, x in enumerate(r):
        o.paste(x, (x0, 0))
        if i < len(text): d = ImageDraw.Draw(o); d.rectangle((x0, 0, x0 + 9 + 7 * len(text[i]), 17), fill=(0, 0, 0)); d.text((x0 + 4, 3), text[i], fill=(255, 255, 255))
        x0 += x.width + 6
    return o
def stack(rows, f): o = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 6 for r in rows)), (20, 20, 20)); [o.paste(r, (0, sum(q.height + 6 for q in rows[:i]))) for i, r in enumerate(rows)]; o.save(P / f'review/stopP2_{f}.png'); print(f, o.size)
n = I(P / 'review/inputs/stand.png'); u = lambda d, k: I(F / d / f'{k}_1000_L0.png')
stack([row([n.crop((100, 200, 300, 450)), n.crop((500, 200, 700, 450)), G('s', '01-face_1').crop((690, 690, 910, 900)), G('s', '02-face_2').crop((690, 690, 910, 900))], 620, ('sprite', 'sprite', 'game, front', 'game, three-quarter')), row([u('under2', k).crop((410, 300, 790, 790)) for k in ('s0', 's35', 's145', 's180', 's215')], 600, [f'game, cloak away, {a}' for a in ('front', '35', '145', 'back', '215')])], 'jerkin')
stack([row([u(d, k).crop((440, 500, 790, 850)) for k in ('s180', 's215', 'a145', 'a180', 'a215')], 520, [f'{w}: {a}' for a in ('stand 180', 'stand 215', 'Attack2 145', 'Attack2 180', 'Attack2 215')]) for d, w in (('underold', 'STOP P'), ('under2', 'now'))] + [row([u('shirt2', k).crop((390, 210, 850, 870)) for k in ('a16b', 'a22b', 'a28b', 'a22l', 'a22r')], 420, ['with cloak, Attack2 ' + k for k in ('16 back', '22 back', '28 back', '22 145', '22 215')])], 'undershirt')
C = (420, 330, 940, 850); stack([row([u('death', f'd{f}{k}').crop(C) for f in (19, 20, 21, 22, 23)], 460, [f'frame {f} {w}' for f in (19, 20, 21, 22, 23)]) for k, w in (('f', 'front'), ('r', 'front-right'), ('b', 'back-left'))] + [row([u('deathtop', f'd{f}f').crop(C) for f in (19, 20, 21, 22, 23)], 460, [f'frame {f} closer' for f in (19, 20, 21, 22, 23)])], 'death')
V = [k for k in ('sf', 'sq', 'ss', 'sb', 'wk', 'rn', 'at', 'dh') if (F / f'lv/{k}_550_L0.png').exists()]; stack([row([fit('lv', f'{k}_550_L{l}') for k in V], 600, [f'LOD{l} {k}' for k in V]) for l in (0, 1)], 'lod1')
f = P / 'work/tmp/dp1.png'      # glbfilm.py work/lod0.glb clip=Death:12-38 n=7 az=160:55,200:55,20:60 px=420 size=.9 follow="Bip01 Neck"
if f.exists(): im = I(f); stack([row([im.crop((i * 420, r * 420, i * 420 + 420, r * 420 + 420)) for i in range(7)], 420, [f'Death {round(12 + i * 26 / 6)}' for i in range(7)]) for r in (0, 1)], 'death_fold')
