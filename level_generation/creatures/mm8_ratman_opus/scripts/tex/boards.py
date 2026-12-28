"""boards.py: the numbered STOP B boards from game pictures (review/ingame/g_*, before*) and the sprite sheets -> review/stopB/1..6*.png"""
from PIL import Image, ImageDraw
from pathlib import Path
P = Path(__file__).resolve().parents[2]; G = P / 'review/ingame'; O = P / 'review/stopB'; op = lambda f: Image.open(f).convert('RGB')
def board(name, rows, bg=(24, 24, 26)):
    """rows of (label, picture); every row at its own height"""
    W = max(sum(i.width + 6 for _, i in r) for r in rows); H = sum(max(i.height for _, i in r) + 34 for r in rows); o = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(o); y = 0
    for r in rows:
        x = 0
        for l, i in r: d.text((x + 6, y + 4), l, fill=(235, 235, 235), font_size=20); o.paste(i, (x, y + 30)); x += i.width + 6
        y += max(i.height for _, i in r) + 34
    o.save(O / name); print(O / name, o.size)
def fit(i, h): return i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
t = op(P / 'review/lead_native/tiers.png'); w, h = t.width // 3, t.height // 3
sp = lambda r, c: t.crop((c * w, r * h, (c + 1) * w, (r + 1) * h))
cl = (150, 440, 1550, 900)
board('1_tiers_near.png', [[(f'sprite {n}', sp(r, c).resize((round(w * .8), round(h * .8)), Image.LANCZOS)) for r, n in ((2, 'C'), (1, 'B'), (0, 'A')) for c in (0,)] + [('sprite, side', sp(0, 1).resize((round(w * .8), round(h * .8)), Image.LANCZOS))], [('new, game, close', op(G / 'g_stand/01-close.png').crop(cl))], [('installed, game, close (HUD on)', op(G / 'before/01-close.png').crop(cl))], [('new from behind and the sides', op(G / 'g_back/01-close.png').crop(cl))]])
nr, md = (400, 370, 1200, 700), (560, 380, 1040, 560)
board('2_tiers_far.png', [[('new, near', op(G / 'g_stand/02-near.png').crop(nr)), ('installed, near', op(G / 'before/02-near.png').crop(nr))], [('new, far, 1:1 doubled', op(G / 'g_stand/03-mid.png').crop(md).resize((960, 360), Image.NEAREST)), ('installed, far', op(G / 'before/03-mid.png').crop(md).resize((960, 360), Image.NEAREST))]])
f = lambda r, n, k, b: (f'{n} {k}', op(G / r / f'{n}_{k:02d}.png').crop(b))
board('4_attack_game.png', [[f('g_fight', 'fight', k, (440, 230, 1120, 780)) for k in q] for q in ((5, 6, 7, 8), (9, 10, 11, 12))])
wk = (330, 380, 1230, 740)
board('5_walk_run_game.png', [[f('g_walk', 'walk', k, wk) for k in q] for q in ((40, 42, 44), (78, 82, 86))] + [[f('g_chase', 'chase', k, (620, 380, 980, 860)) for k in (17, 19, 21, 23, 25, 27, 29)]])
board('6_death_corpse_dark.png', [[f('g_dead', 'dead', k, (380, 300, 1220, 460)) for k in (1, 2)], [('corpse, front', op(G / 'g_corpse/03-front_close.png').crop((80, 260, 1500, 640))),], [('corpse, from the head', op(G / 'g_corpse/02-behind.png').crop((80, 200, 1500, 900)))], [('dark tomb, close', op(G / 'g_dark/01-close.png').crop((100, 440, 1520, 900)))]])
h = op(O / 'head.png'); s = h.height; a, b = op(G / 'g_look/look_02.png'), op(G / 'g_stand/01-close.png')
board('3_head.png', [[(n, h.crop((i * s, 0, (i + 1) * s, s))) for i, n in ((0, 'front, 1:1'), (1, 'quarter'), (2, 'side'))], [('from below left', h.crop((3 * s, 0, 4 * s, s))), ('collar from behind', h.crop((4 * s, 0, 5 * s, s))), ('game, head turned to the party, 1:1', a.crop((640, 560, 1540, 900)))]])
