"""boards_b.py list | make [names]: the textured pictures for STOP B: sprites in the palette of the tier above the model in the same views. `list` prints one line per picture for tview.py (name, tier, specs); `make` puts the rows together -> review/stopB/."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp'; NV = P.parent / 'mm6_bar1/native_variants'; O = P / 'review/stopB'; A5 = (0, -45, -90, -135, 180); c = np.load(P / 'work/clips.npz'); PX = 560; K = .9935
def at(cl, f, z=.83, y=.5): p = c[cl + '|p'][f, 0]; return f'{p[0]:.2f},{p[1] * y:.2f},{z}'
def row(cl, fr, az, size, el=0, z=.83): return [f'{cl}:{f}:{az}:{el}:{at(cl, f, z)}:{size}' for f in fr]
F_ = lambda cl, n: [round(i * (len(c[cl + '|R']) - 1) / n) for i in range(n)]
B = {}
for t, pal in zip('abc', (663, 664, 665)): B[f'1_turnaround_{t}'] = (t, [([f'sta{v}' for v in range(5)], pal)], [[f'Standing:0:{a}:0:0,0,.84:1.86' for a in A5]])
AT = (3, 9, 13, 16, 17, 20, 28)
B['3_attack'] = ('b', [([f'at{q}0' for q in 'abcdef'], 664)], [row('Attack', AT, 0, 2.3, 5, .98), row('Attack', AT, 90, 2.3, 0, .98)])
B['4_walk'] = ('b', [([f'wa{q}0' for q in 'abcdef'], 664), ([f'wa{q}2' for q in 'abcdef'], 664)], [row('Walking', F_('Walking', 6), 0, 1.9), row('Walking', F_('Walking', 6), -90, 1.9)])
B['5_runs'] = ('b', [], [row('Jog', F_('Jog', 6), 0, 1.9), row('Jog', F_('Jog', 6), 90, 1.9), row('Sprint', F_('Sprint', 6), 90, 1.9)])
B['6_death'] = ('b', [([f'de{q}0' for q in 'abcdef'], 664)], [row('Death', (5, 11, 17, 23, 29, 39), 0, 2.2), row('Death', (5, 11, 17, 23, 29, 39), 90, 2.2)])
B['6b_corpse'] = ('b', [(['def0'], 664)], [['Dead:0:0:10:0,-.2,.3:1.9', 'Dead:0:0:55:0,-.2,.2:1.9', 'Dead:0:90:12:0,-.2,.3:1.9', 'Dead:0:180:30:0,-.2,.2:1.9']])
B['7_hit_fidget'] = ('b', [([f'wi{q}0' for q in 'bcde'] + [f'fi{q}0' for q in 'bcde'], 664)], [row('Hit', (2, 5, 8, 12), 0, 1.9) + row('Fidget', (12, 26, 42, 60), 0, 1.9)])
B['2_head'] = ('b', [], [['Standing:0:0:0:0,-.05,1.55:.36', 'Standing:0:-40:3:0,-.05,1.55:.36', 'Standing:0:-90:0:0,-.02,1.55:.36', 'Standing:0:90:0:0,-.02,1.55:.36', 'Standing:0:180:5:0,0,1.52:.42', 'Standing:0:0:35:0,-.05,1.55:.38']])
def native(n, pal, W, H, k):
    a = np.asarray(Image.open(NV / f'bar1{n}_{pal}.png').convert('RGBA')); m = (a[..., 3] > 0) & ~((a[..., 0] > 240) & (a[..., 1] < 20) & (a[..., 2] > 240)); ys, xs = np.nonzero(m); a = a.copy(); a[..., 3] = m * 255; im = Image.fromarray(a).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST); o = Image.new('RGB', (W, H), (150, 156, 168)); o.paste(im, ((W - im.width) // 2, H - round(.04 * H) - im.height), im); ImageDraw.Draw(o).text((8, 6), f'sprite {n}', fill=(20, 20, 20)); return o
if sys.argv[1] == 'list':
    for n, (t, nat, rows) in B.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        print(n, t, *[x for r in rows for x in r])
else:
    for n, (t, nat, rows) in B.items():
        f = T / f'sb_{n}.png'
        if not f.exists() or (len(sys.argv) > 2 and n not in sys.argv[2:]): continue
        im = Image.open(f).convert('RGB'); S = im.height; cells = [im.crop((i * S, 0, i * S + S, S)) for i in range(im.width // S)]; w = max(len(r) for r in rows) * S; out = []; size = float(rows[0][0].split(':')[-1]); k = 1.62 / size * S / 236
        for names, pal in nat: r = Image.new('RGB', (w, S), (150, 156, 168)); q = w // len(names) if len(names) > 1 else S; [r.paste(native(x, pal, q, S, k), (i * q, 0)) for i, x in enumerate(names)]; out.append(r)
        i = 0
        for r_ in rows:
            r = Image.new('RGB', (w, S), (150, 156, 168))
            for j, x in enumerate(r_): e = cells[i]; q = x.split(':'); ImageDraw.Draw(e).text((8, 6), f'{q[0]} {q[1]}, seen from {q[2]} deg' + (' BLOW' if q[0] == 'Attack' and q[1] == '17' else ''), fill=(20, 20, 20)); r.paste(e, (j * S, 0)); i += 1
            out.append(r)
        W = Image.new('RGB', (w, S * len(out))); [W.paste(r, (0, S * i)) for i, r in enumerate(out)]; W.save(O / f'{n}.png'); print(O / f'{n}.png', W.size)
