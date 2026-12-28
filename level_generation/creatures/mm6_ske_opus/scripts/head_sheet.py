"""head_sheet.py: pictures for the lead out of the game (head_game.sh) -> review/head/: 1_one_metre.png, 2_three_five_metres.png (rows: installed, ours before, new; crops around the head at game pixels, enlarged), 3_tiers.png"""
import glob
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
P = Path(__file__).resolve().parents[1]; O = P / 'review/head'; O.mkdir(parents=True, exist_ok=True); F = ImageFont.load_default(26)
def shots(n): return [Image.open(f).convert('RGB') for f in sorted(glob.glob(str(P / f'review/ingame/head_{n}/*.png')))[:3]]
def crop(m, cx, cy, w, h, k): return m.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)).resize((w * k, h * k), Image.LANCZOS)
def sheet(rows, f):
    w, h = rows[0][1][0].size; s = Image.new('RGB', (max(len(r) for _, r in rows) * w, len(rows) * (h + 36)), (24, 24, 28)); d = ImageDraw.Draw(s)
    for i, (t, r) in enumerate(rows): d.text((10, i * (h + 36) + 3), t, fill=(235, 235, 235), font=F); [s.paste(m, (j * w, i * (h + 36) + 36)) for j, m in enumerate(r)]
    s.save(O / f); print(O / f, s.size)
V = (('old', 'installed'), ('before', 'ours before'), ('new', 'new'))
sheet([(f'{t}, 1 m: front, three-quarter, side (game pixels x3)', [crop(m, x, 402, 260, 280, 3) for m, x in zip(shots(f'{v}_1m'), (820, 870, 885))]) for v, t in V], '1_one_metre.png')
if __name__ == '__main__' and glob.glob(str(P / 'review/ingame/head_before_5m/*.png')):
    sheet([(f'{t}: 3 m (x3), then 5 m (x4)', [crop(m, 800, 440, 200, 160, 3).resize((600, 480)) for m in shots(f'{v}_3m')] + [crop(m, 800, 440, 150, 120, 4) for m in shots(f'{v}_5m')]) for v, t in V], '2_three_five_metres.png')
    at = lambda n, ys, w=260, h=280, k=3: [crop(m, 803, y, w, h, k) for m, y in zip(shots(n), ys)]
    sheet([('new, day, 1 m: A, B, C (x3)', at('tiers', (385, 385, 350))), ('new, tomb, 1.1 m: A, B, C (x3)', at('tomb', (335, 365, 350))), ('new, day, 3 m: A, B, C (x6)', at('tiers3', (425, 355, 285), 130, 140, 6))], '3_tiers.png')
