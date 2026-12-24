"""net_strip.py <out.png>: eight consecutive film frames (1/60 s) of the thighs, enlarged, from net_test.py film: Jog front and Walking side, three distances, LOD0 above LOD1."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20); W, H = 250, 150; R = [(c, v, d, l) for c, v in (('Jog', 0), ('Walking', 90)) for d in (230, 380, 550) for l in (0, 1)]; o = Image.new('RGB', (W * 8, H * len(R)))
for y, (c, v, d, l) in enumerate(R):
    k = 97200 / d
    for i in range(8): im = Image.open(P / f'review/ingame/net_net_{l}/{c}_{v}_{d}_{i + 8:02d}.png').convert('RGB'); w = .26 * k; h = w * H / W; cy = 450 - .045 * k; o.paste(im.crop((round(800 - w / 2), round(cy - h / 2), round(800 + w / 2), round(cy + h / 2))).resize((W, H), Image.LANCZOS), (W * i, H * y))
    ImageDraw.Draw(o).text((6, H * y + 4), f'{c}, {"side" if v else "front"}, {d}, LOD{l}', font=F, fill=(255, 235, 140), stroke_width=2, stroke_fill=(0, 0, 0))
o.save(sys.argv[1]); print(o.size)
