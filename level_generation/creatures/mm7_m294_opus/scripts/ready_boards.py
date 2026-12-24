"""ready_boards.py: boards for "ready to install" from the game shots d1 (heads, LODs), d2 and d3 (bodies turned 35 and 54 degrees) and d1_fight -> review/ready/."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; O = P / 'review/ready'; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24)
def shot(d, n): return Image.open([x for x in sorted((G / d).glob('*.png')) if x.stem.endswith(n)][0]).convert('RGB')
def cell(d, n, box, S, text): im = shot(d, n).crop(box).resize((S, round(S * (box[3] - box[1]) / (box[2] - box[0]))), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), text, font=F, fill=(255, 235, 140), stroke_width=2, stroke_fill=(0, 0, 0)); return im
def board(name, rows):
    w = max(sum(c.width for c in r) for r in rows); o = Image.new('RGB', (w, sum(r[0].height for r in rows))); y = 0
    for r in rows:
        x = 0
        for c in r: o.paste(c, (x, y)); x += c.width
        y += r[0].height
    o.save(O / name); print(O / name, o.size)
H = (610, 290, 960, 640)
board('1_heads_lods.png', [[cell('d1_near' + l, f'{v}_{k}', H, 560, f'LOD{l or 0} {k.upper()}') for v, k in (('head', 'a'), ('head34', 'a'), ('head34', 'b'))] for l in ('', '1', '2', '3')])
T = (450, 150, 1150, 850); board('2_look_turn.png', [[cell('d2_near', 'bust_' + k, T, 640, f'body turned {a}, head to the player') for k, a in zip('abc', (35, 0, -35))], [cell('d3_near', 'bust_' + k, T, 640, f'body turned {a}, limit 35') for k, a in zip('abc', (54, 20, -54))]])
board('3_tiers_game.png', [[cell('d1_near', 'play', (400, 280, 1200, 760), 1900, 'A right, B middle, C left')], [cell('d1_near', 'all', (100, 60, 1500, 900), 1900, '')]])
K = (560, 170, 1060, 670); board('4_cast_close_game.png', [[cell('d1_close', n, K, 640, 'Cast, game') for n in r] for r in (('approach_01', 'approach_02', 'approach_03'), ('fight_02', 'fight_08', 'fight_09'))])
board('6_lod1_back_game.png', [[cell('d1_back1', 'bust_' + k, (500, 200, 1000, 700), 640, f'LOD1 {k.upper()} from behind') for k in 'abc']])
