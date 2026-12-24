"""stop_b.py: the sheets of STOP B from the game pictures of runs.sh (review/ingame/b_*, work/reduce/film/bl|bd|bdt): review/stopB_*.png."""
from pathlib import Path
import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = lambda r, f: Image.open(P / f'review/ingame/{r}/{f}.png').convert('RGB'); F = P / 'work/reduce/film'
def row(c, H, text=()):
    r = [x.resize((round(x.width * H / x.height), H), Image.LANCZOS) for x in c]; o = Image.new('RGB', (sum(x.width + 6 for x in r), H), (20, 20, 20)); x0 = 0
    for i, x in enumerate(r):
        o.paste(x, (x0, 0))
        if i < len(text): d = ImageDraw.Draw(o); d.rectangle((x0, 0, x0 + 8 + 7 * len(text[i]), 16), fill=(0, 0, 0)); d.text((x0 + 4, 3), text[i], fill=(255, 255, 255))
        x0 += x.width + 6
    return o
def stack(rows, name):
    o = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 6 for r in rows)), (20, 20, 20)); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height + 6
    o.save(P / f'review/stopB_{name}.png'); print(name, o.size)
B = [(1130, 410, 1420, 900), (655, 410, 945, 900), (180, 410, 470, 900)]; T = 'ABC'
stack([row([I(f'b_t{t}', '01-close').crop(b) for b in B], 620, [f'{k} {n}' for k in T]) for t, n in ((0, 'front'), (40, 'three-quarter'), (90, 'side'), (180, 'back'))], 'tiers')
stack([row([I(f'b_f{t}', f'0{k}-face_{k}').crop((500, 330, 1100, 900)) for k in (1, 2, 3)], 560, [f'{k} {t} degrees' for k in T]) for t in (0, 35)], 'faces')
stack([row([I(r, '02-near').crop((300, 330, 1300, 760))], 560, [t]) for r, t in (('before', 'old model'), ('b_t0', 'new model'), ('b_m406', 'mm7_m406 for comparison'))], 'beside')
LG = lambda d, k: next(Image.open(f).convert('RGB') for f in sorted((F / d).glob(f'{k}_*_L0.png')))
S = dict(Attack=(.12, .22, .30, .375, .45, .60), Attack2=(.12, .22, .28, .34, .42, .56), AttackRanged=(.12, .25, .35, .417, .50, .64), Hit=(.06, .14, .24, .36, .50, .66))
for c, tt in S.items(): stack([row([LG(f'b{c}', f'c{i}{k}') for i in range(6)], 380, [f'{c} {s} s, {w}' for s in tt]) for k, w in (('f', 'front'), ('s', 'side'))], c.lower())
LK = ['left 40, up 20', 'right 40, up 20', 'left 40, down 8', 'right 40, down 8', 'up 20', 'down 8']
stack([row([LG('blook', f'l{i}a').crop((340, 360, 900, 920)) for i in q], 480, [LK[i] for i in q]) for q in ((0, 1, 2), (3, 4, 5))] + [row([LG('blook', k).crop((340, 360, 900, 920)) for k in ('l1b', 'l2b', 'l4c')], 480, ['B ' + LK[1], 'B ' + LK[2], 'C ' + LK[4]])], 'look')
w = [I('b_fight', f'{k}').crop((500, 160, 1500, 760)) for k in ('approach_02', 'approach_08', 'fight_01', 'fight_04', 'fight_07', 'fight_10', 'fight_13', 'fight_16', 'fight_19')]; stack([row(w[i:i + 3], 420) for i in (0, 3, 6)], 'fight')
X = [('x0a', 'A front'), ('x90a', 'A his right'), ('x180a', 'A behind'), ('x270a', 'A his left'), ('x45b', 'B'), ('x225b', 'B'), ('x135c', 'C'), ('x315c', 'C')]
stack([row([LG('bdead', k).crop((220, 300, 1020, 960)) for k, _ in X[i:i + 4]], 460, [n for _, n in X[i:i + 4]]) for i in (0, 4)], 'corpse')
def alone(k, m=14): im = Image.open(F / 'bl' / f'{k}.png').convert('RGB'); a = np.asarray(Image.open(F / 'bl' / f'{k}_m.png').convert('RGB')).astype(int); b = np.abs(a - a[2, 2]).max(2) > 24; y, x = np.nonzero(b); return im.crop((max(0, x.min() - m), max(0, y.min() - m), min(im.width, x.max() + m), min(im.height, y.max() + m)))
rows = []
for l, px, dp, up in ((1, 550, 825, 0), (2, 220, 330, 1), (3, 88, 132, 2)):
    for q in (up, l): rows.append(row([alone(f'{v}_{dp if v == "dd" else px}_L{q}') for v in ('sf', 'sq', 'sb', 'wk', 'at')], 460, [f'LOD{q} at the largest size of LOD{l}']))
stack(rows, 'levels'); far = []
for l, px in ((1, 550), (2, 220), (3, 88)):      # as large as on the screen, twice
    c = [alone(f'{v}_{px}_L{q}') for v in ('sf', 'sq') for q in (l - 1, l)]; c = [x.crop((0, 0, x.width, round(x.height * .3))) for x in c]; far.append(row([x.resize((x.width * 2, x.height * 2), Image.NEAREST) for x in c], c[0].height * 2 if l == 1 else 300, [f'LOD{q}' for _ in 'ab' for q in (l - 1, l)]))
stack(far, 'level_faces')
C = (220, 300, 1020, 960); D = lambda d, k: Image.open(F / d / f'{k}.png').convert('RGB').crop(C); FR = (16, 19, 21, 24, 29); g, g2 = [sorted((F / d).glob('d19f_*_L0.png'))[0].name[4:-4] for d in ('bd', 'bdt')]
stack([row([D('bd', f'd{f}{k}{g}') for f in FR], 400, [f'frame {f} {w}' for f in FR]) for k, w in (('f', 'front'), ('r', 'his right'), ('l', 'his left'), ('b', 'behind'))] + [row([D('bdt', f'd{f}{k}{g2}') for f in FR], 400, [f'frame {f} steep from above, {w}' for f in FR]) for k, w in (('f', 'front'), ('b', 'behind'))], 'death')
