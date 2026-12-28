"""Boards of the game pictures -> review/stopB/8_*.png: gameboards.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; O = P / 'review/stopB'; F = ImageFont.load_default(22)
def pic(f, w, box=(0, 0, 1, 1), t=''):
    i = Image.open(G / f).convert('RGB'); a, b = i.size; i = i.crop((int(box[0] * a), int(box[1] * b), int(box[2] * a), int(box[3] * b))); i = i.resize((w, round(w * i.height / i.width)), Image.LANCZOS); d = ImageDraw.Draw(i)
    if t: d.rectangle((0, 0, 12 + d.textlength(t, font=F), 30), fill=(0, 0, 0)); d.text((6, 3), t, fill=(255, 255, 0), font=F)
    return i
def table(rows, out, pad=6):
    H = [max(i.height for i in r) for r in rows]; w = max(sum(i.width + pad for i in r) for r in rows); b = Image.new('RGB', (w, sum(H) + pad * len(H)), (60, 60, 60)); y = 0
    for r, h in zip(rows, H):
        x = 0
        for i in r: b.paste(i, (x, y)); x += i.width + pad
        y += h + pad
    b.save(O / out); print(O / out, b.size)
ex = lambda f: (G / f).exists(); L = (('noon', 'noon'), ('shade', 'against the sun, 17:30'), ('dark', 'dungeon'))
table([[pic(f'{k}_{s}/01-close.png', 940, t=f'{n}, {t}') for k, n in (('gold', 'new'), ('sprite', 'original sprite'), ('old', 'installed model')) if ex(f'{k}_{s}/01-close.png')] for s, t in L], '8_game_tiers.png')
table([[pic(f'{k}_noon/{v}.png', 940, (.15, .2, .85, .9), t=n + ', ' + d) for k, n in (('gold', 'new'), ('sprite', 'original sprite'), ('old', 'installed model')) if ex(f'{k}_noon/{v}.png')] for v, d in (('02-near', 'near'), ('03-mid', 'far'))] , '8_game_near_far.png')
table([[pic(f'cand_face{s}/0{i}-face_{i}.png', 940, (.08, .28, .82, 1), t=f'tier {"ABC"[i-1]}, {t}') for i in (1, 2, 3)] for s, t in (('', 'noon'), ('shade', 'against the sun'))] + [[pic('gold_dark/01-close.png', 940, b_, t=f'tier {n_}, dungeon, pixels x2.9') for n_, b_ in (('A', (.74, .10, .94, .40)), ('B', (.40, .10, .60, .40)), ('C', (.07, .10, .27, .40)))]], '8_game_heads.png')
def run(d, stem, ks, cols, w, box, out): fs = [f'{d}/{stem}_{k:02d}.png' for k in ks if ex(f'{d}/{stem}_{k:02d}.png')]; im = [pic(f, w, box, t=f.split('_')[-1][:-4]) for f in fs]; table([im[i:i + cols] for i in range(0, len(im), cols)], out)
run('cand_fight', 'fight', range(1, 31), 6, 470, (.3, .15, .8, .9), '8_game_attack_victim.png'); run('cand_walk', 'walk', range(20, 80, 3), 5, 560, (.36, .33, .72, .60), '8_game_walk.png'); run('cand_chase', 'chase', range(3, 41, 2), 7, 400, (.37, .30, .63, .82), '8_game_chase.png')
run('cand_fight', 'death', range(1, 13), 6, 470, (.25, .15, .8, 1), '8_game_death.png')
table([[pic(f'cand_corpse/0{i}-{n}.png', 1200, t=n) for i, n in ((1, 'front'), (2, 'behind'))], [pic(f'cand_corpse/0{i}-{n}.png', 1200, t=n) for i, n in ((3, 'front_close'), (4, 'behind_close'))]], '8_game_corpse.png')
table([[pic('gold_back/01-close.png', 1400, t='new, back, noon')], [pic(f'cand_look/look_0{i}.png', 697, t='look at the party') for i in (1, 4)]], '8_game_back_look.png')
