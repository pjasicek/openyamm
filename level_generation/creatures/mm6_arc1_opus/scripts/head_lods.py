"""head_lods.py <run> <out.png>: LOD0-3 forced in the game (shoot.sh <run> near near1 near2 near3): head front, three-quarter, play distance; last row grass, dark, day."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1] / 'review/ingame'; n, out = sys.argv[1:]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26); o = Image.new('RGB', (2400, 5 * 520), (24, 24, 28)); D = ImageDraw.Draw(o)
def cell(f, x, y, t):
    a = Image.open(f).convert('RGB'); w, h = a.size; c = a.crop((int(w * .5 - h * .36), int(h * .36), int(w * .5 + h * .36), int(h * .83))) if t[:3] == 'LOD' and 'far' not in f.name else a.crop((int(w * .15), int(h * .2), int(w * .85), int(h * .8))); o.paste(c.resize((796, 516), 3), (x, y)); D.text((x + 8, y + 6), t, fill='white', font=F, stroke_width=2, stroke_fill='black')
for i, l in enumerate(('', '1', '2', '3')):
    for k, s in enumerate(('01-head_a', '06-head34_b', '14-far1')): cell(P / f'{n}_near{l}/{s}.png', k * 800, i * 520, f'LOD{l or 0}')
for k, m in enumerate(('grass', 'dark', 'day')): f = sorted((P / f'{n}_{m}').glob('0*.png'))[0]; cell(f, k * 800, 4 * 520, m)
o.save(out); print(out, o.size)
