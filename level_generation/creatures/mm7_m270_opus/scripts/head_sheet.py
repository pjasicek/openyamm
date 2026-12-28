"""head_sheet.py: viewer close ups of the head, installed / before / now, front and three-quarter, one row per tier (view_head.py old= before= now= -> work/dark/shots) -> review/dark/before_after.png; the pictures from the game go to review/dark/before_after_game.png (dark_sheet.py)."""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; S = P / 'work/dark/shots'; N = (('old', 'installed'), ('before', 'before'), ('now', 'now')); B = dict(front=(615, 150, 1115, 900), quarter=(615, 150, 1115, 900)); k = 1.2; w, h = int(500 * k), int(750 * k); o = Image.new('RGB', (6 * w, 3 * h))
for t in range(3):
    for i, v in enumerate(B):
        for j, (n, lab) in enumerate(N): a = Image.open(S / f'm270_{n}_{v}{t}.png').convert('RGB').crop(B[v]).resize((w, h), Image.LANCZOS); ImageDraw.Draw(a).text((10, 8), f'{lab}, tier {"ABC"[t]}', fill=(255, 235, 90), font_size=26); o.paste(a, ((i * 3 + j) * w, t * h))
o.save(P / 'review/dark/before_after.png'); print(o.size)
