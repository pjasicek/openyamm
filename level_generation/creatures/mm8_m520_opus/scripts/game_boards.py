"""game_boards.py: boards of the in-game pictures (review/ingame/<run>) -> review/stopB/game_*.jpg. Left new, middle original sprite, right installed model."""
import glob, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; O = P / 'review/stopB'; FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
def pic(run, i, crop=None, w=900, text=''):
    m = Image.open(sorted(glob.glob(str(P / f'review/ingame/{run}/*.png')))[i]).convert('RGB'); m = m.crop(crop) if crop else m; m = m.resize((w, round(w * m.height / m.width)), Image.LANCZOS) if w else m; ImageDraw.Draw(m).text((8, 6), text, font=FT, fill='white', stroke_width=2, stroke_fill='black'); return m
def board(name, rows, q=90):
    W = max(sum(m.width for m in r) for r in rows); H = sum(max(m.height for m in r) for r in rows); o = Image.new('RGB', (W, H)); y = 0
    for r in rows:
        x = 0
        for m in r: o.paste(m, (x, y)); x += m.width
        y += max(m.height for m in r)
    o.save(O / f'{name}.jpg', quality=q); print(name, o.size)
B = (250, 150, 1350, 820); B2 = (250, 90, 1350, 760); M = (380, 200, 1280, 680); FR = (480, 330, 1080, 660); have = lambda r: bool(glob.glob(str(P / f'review/ingame/{r}/*.png')))
def go(n):
    if n == 'compare': board('game_new_sprite_installed', [[pic(f'{r}_{k}', i, c, 860, f'{t}, {l}') for r, t in (('g', 'new'), ('sprite', 'sprite'), ('old', 'installed'))] for k, i, c, l in (('noon', 0, B, 'noon'), ('against', 0, B2, '08:00 against the sun'), ('dark', 0, (400, 200, 1200, 800), 'dungeon'), ('near', 1, M, 'far'), ('near', 2, FR, 'farthest'))])
    if n == 'heads': board('game_heads_1m', [[pic('g_face', 0, (400, 60, 1200, 760), 800, 'A'), pic('g_face', 1, (400, 60, 1200, 760), 800, 'B'), pic('g_face', 2, (400, 60, 1200, 760), 800, 'C'), pic('old_face', 1, (400, 60, 1200, 760), 800, 'installed')]])
    if n in ('attack', 'walk', 'run'): board(f'game_{n}', [[pic(f'g_{n}', r * 5 + c, (200, 60, 1400, 860), 620, f'{r * 5 + c + 1}') for c in range(5)] for r in range(4)])
    if n == 'corpse': board('game_corpse', [[pic('g_corpse', 0), pic('g_corpse', 1)], [pic('g_corpse', 2), pic('g_corpse', 3)]])
    if n in ('fight', 'dead', 'look'): k = len(glob.glob(str(P / f'review/ingame/g_{n}/*.png'))); board(f'game_{n}', [[pic(f'g_{n}', i, None, 620, str(i + 1)) for i in range(r, min(r + 4, k))] for r in range(0, k, 4)])
    if n == 'victim': board('game_attack_victim', [[pic('v_attack', r * 5 + c, (300, 0, 1300, 900), 620, f'{r * 5 + c + 1}') for c in range(5)] for r in range(4)])
    if n == 'turns': board('game_turns', [[pic('g_near', 0, B), pic('g_side', 0, B), pic('g_back', 0, B)]])
for n in sys.argv[1:]: go(n)
