"""Labelled sheet of the blow from the victim's eyes, from work/tmp/att_big.png (one row of eight cells 560x620)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; G = Image.open(P / 'work/tmp/att_big.png').convert('RGB'); S = Image.new('RGB', (2240, 1246), (255, 255, 255)); d = ImageDraw.Draw(S); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
for k, n in enumerate((2, 7, 11, 15, 19, 25, 27, 29)):
    x, y = k % 4 * 560, k // 4 * 626; S.paste(G.crop((k * 560, 0, k * 560 + 560, 620)), (x, y)); d.text((x + 8, y + 6), f'frame {n}', (255, 255, 0), font=f)
S.save(P / 'review/stopA/4_attack_eyes_large.png')
