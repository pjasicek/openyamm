"""game_board.py: game pictures of STOP B: candidate above, original sprites (x1) below, day and dungeon, front and back; colour table of large areas"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; F = P / 'work/film'; O = P / 'review/claude' / __import__('os').environ.get('BOARDS', 'stop_b')
def lab(im, t): d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 + 7 * len(t), 18), fill=(20, 20, 20)); d.text((5, 3), t, fill=(255, 220, 120)); return im
for s in __import__('os').environ.get('SPOTS', 'day dark').split():
    rows = [[lab(Image.open(F / f'{s}{b}{k}/02-2_near.png').convert('RGB').crop((150, 0, 1450, 900)), f'{n}, {s}, {"back" if b else "front"}') for b in ('', '_back')] for k, n in (('', 'candidate'), ('_spr', 'original sprite'))]
    w, h = rows[0][0].size; im = Image.new('RGB', (2 * w + 4, 2 * h + 4))
    for j, r in enumerate(rows):
        for i, x in enumerate(r): im.paste(x, (i * (w + 4), j * (h + 4)))
    im.save(O / f'game_{s}.jpg', quality=92); print(O / f'game_{s}.jpg', im.size)
    im = Image.new('RGB', (1600, 904 * 1)); im.paste(Image.open(F / f'{s}/01-1_close.png').convert('RGB'), (0, 0)); im.save(O / f'game_{s}_close.jpg', quality=92)
