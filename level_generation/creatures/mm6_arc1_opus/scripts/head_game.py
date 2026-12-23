"""head_game.py <old run> <installed run> <candidate run> <out.png>: heads in the game side by side (shoot.sh <name> near): front, three-quarter, left of tier A, front of tiers B and C, all from behind, all three at play distance."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; R = P / 'review/ingame'; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24); rows = [('01-head_a', (450, 100, 1150, 800), 620), ('02-head34_a', (450, 100, 1150, 800), 620), ('03-headl_a', (450, 100, 1150, 800), 620), ('05-head_b', (450, 100, 1150, 800), 620), ('19-back', (200, 200, 1400, 875), 620), ('13-all', (200, 200, 1400, 875), 620)]; W = 620
y, ims = 0, []
for f, b, w in rows:
    h = round(w * (b[3] - b[1]) / (b[2] - b[0]))
    for c, r in enumerate(sys.argv[1:4]): ims.append((c * (W + 6), y, Image.open(R / r / f'{f}.png').convert('RGB').crop(b).resize((w, h), Image.LANCZOS), ('old', 'installed', 'candidate')[c]))
    y += h + 6
o = Image.new('RGB', (3 * W + 12, y)); d = ImageDraw.Draw(o)
for x, t, im, n in ims: o.paste(im, (x, t)); d.text((x + 10, t + 8), n, fill=(255, 255, 255), font=F, stroke_width=3, stroke_fill=(0, 0, 0))
o.save(P / sys.argv[4]); print('WROTE', P / sys.argv[4], o.size)
