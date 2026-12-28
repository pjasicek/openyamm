"""Board of game.py shoot levels -> review/claude/e/9_game_levels.png: which level the game took by itself at each distance, then both levels side by side at the switch, as seen and enlarged"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
F = Path(__file__).resolve().parents[2] / 'review/claude/game/levels'; J = json.loads((F / 'plan.json').read_text()); Q = {q['name']: q for q in J['shots']}; im = {n: Image.open(next(F.glob(f'*-{n}.png'))).convert('RGB') for n in Q}
def box(d):          # both ogres in the picture (camera looks between them)
    k = J['focal'] / d; w = 235 * k; W, H = im['L01_100_auto'].size; return tuple(int(v) for v in (max(W / 2 - w, 0), max(H / 2 - 135 * k, 0), min(W / 2 + w, W), min(H / 2 + 165 * k, H)))
for i in range(3):
    for r in (94, 86, 80):
        a, n, f = (np.asarray(im[f'L{i}{i + 1}_{r:03d}_{x}'].crop(box(Q[f'L{i}{i + 1}_{r:03d}_auto']['distance'])), float) for x in ('auto', f'lod{i}', f'lod{i + 1}'))
        D = lambda p, q: (np.abs(p - q).max(2) > 12).sum(); m = np.abs(n - f).max(2) > 12; print(f'LOD{i}/{i + 1} at {r} % of the limit, {Q[f"L{i}{i + 1}_{r:03d}_auto"]["distance"]} units: pixels that differ, own choice to nearer {D(a, n)}, to farther {D(a, f)}, nearer to farther {D(n, f)}; mean brightness nearer {n[m].mean():.1f} farther {f[m].mean():.1f}; whole box {n.mean():.2f} {f.mean():.2f}')
cw = 1180; rows = []
for i in range(3):
    n0 = f'L{i}{i + 1}_086'; b = box(Q[n0 + '_auto']['distance']); h = round(cw * (b[3] - b[1]) / (b[2] - b[0])); r = Image.new('RGB', (cw * 2 + 10, h + 26), (40, 40, 45))
    for j, l in enumerate((i, i + 1)):
        c = im[f'{n0}_lod{l}'].crop(b); r.paste(c.resize((cw, h), Image.LANCZOS if c.width > cw else Image.NEAREST if i == 2 else Image.BICUBIC), (j * (cw + 10), 26)); ImageDraw.Draw(r).text((j * (cw + 10) + 6, 7), f'LOD{l} at {Q[n0 + "_auto"]["distance"]} units, where the game changes from LOD{i} to LOD{i + 1}; {c.width} pixels wide in the game, shown x{cw / c.width:.1f}', fill=(255, 255, 120))
        if i: r.paste(c, (j * (cw + 10) + 4, 30))
    rows.append(r)
o = Image.new('RGB', (cw * 2 + 10, sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
p = F.parents[1] / 'e/9_game_levels.png'; o.save(p); print(p, o.size)
