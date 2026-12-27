"""films.py: film strips before above after for review/user1: joins the pictures strip.py made of work/frozen/clips.npz and work/calm/clips.npz (work/tmp/fa_<clip>_<view>_<0 or 1>.png)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; T, O = P / 'work/tmp', P / 'review/user1'; O.mkdir(exist_ok=True); FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
for c, views in (x.split('=') for x in sys.argv[1:]):
    rows = [(v, k, Image.open(T / f'fa_{c}_{v}_{k}.png').convert('RGB')) for v in views.split(',') for k in (0, 1)]; W = Image.new('RGB', (max(r[2].width for r in rows), sum(r[2].height + 30 for r in rows)), (18, 18, 20)); y = 0; g = ImageDraw.Draw(W)
    for v, k, im in rows: g.text((8, y + 2), f'{c}, {v}: {"AFTER" if k else "BEFORE"}', font=FT, fill=(150, 240, 150) if k else (255, 170, 140)); W.paste(im, (0, y + 30)); y += im.height + 30
    W.save(O / f'{c.lower()}.png'); print(O / f'{c.lower()}.png', W.size)
