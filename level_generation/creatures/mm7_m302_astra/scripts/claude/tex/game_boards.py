"""game_boards.py: pictures of game_b.sh on boards: model above, original sprite of the same rows, place and light below -> review/claude/stop_b/game_<day|dungeon>.jpg, game_faces.jpg, game_strike.jpg"""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[3]; F = P / 'work/film'; O = P / 'review/claude' / __import__('os').environ.get('BOARDS', 'stop_b2'); IDS = ('322 323 324', '325 326 327', '328 329 330')
def pic(run, name, box, k=1., size=None):
    im = Image.open(F / run / name).convert('RGB').crop(box); im = im.point(lambda v: min(255, int(v * k))) if k != 1 else im; return im.resize(size, Image.LANCZOS) if size else im
def board(rows, out):
    w, h = rows[0][0][0].size; b = Image.new('RGB', (len(rows[0]) * (w + 6), len(rows) * (h + 6)), (80, 80, 80)); d = ImageDraw.Draw(b)
    for j, r in enumerate(rows):
        for i, (im, t) in enumerate(r): b.paste(im, (i * (w + 6), j * (h + 6))); d.rectangle((i * (w + 6), j * (h + 6), i * (w + 6) + 7 * len(t) + 8, j * (h + 6) + 14), fill=(0, 0, 0)); d.text((i * (w + 6) + 4, j * (h + 6) + 1), t, fill=(255, 255, 255))
    b.save(O / out, quality=91); print(O / out, b.size)
for sp, name, k in (('day', 'game_day.jpg', 1.), ('dark', 'game_dungeon.jpg', 1.)):
    rows = [[(pic(f'{sp}{s}{i + 1}', '02-2_near.png', (230, 480, 1390, 900)), f'{IDS[i]} {n}') for i in range(3)] for s, n in (('', 'model'), ('s', 'original sprite'))]
    if sp == 'dark': rows += [[(pic(f'dark{s}{i + 1}', '02-2_near.png', (230, 480, 1390, 900), 2.5), f'{IDS[i]} {n}, picture brightened 2.5 times') for i in range(3)] for s, n in (('', 'model'), ('s', 'original sprite'))]
    board(rows, name)
board([[(pic(f'day{i + 1}', f'0{3 + j}-4_face{j}.png', (350, 240, 1250, 900), 1., (600, 440)), f'{IDS[i].split()[j - 1]}') for j in (1, 2, 3)] for i in range(3)], 'game_faces.jpg')
fs = sorted((F / 'strike').glob('clip_*.png')); print(len(fs)); board([[(Image.open(f).convert('RGB').resize((640, 360)), f.stem) for f in fs[a:a + 5]] for a in range(0, min(len(fs), 40), 5)], 'game_strike.jpg')
