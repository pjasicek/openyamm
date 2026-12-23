"""Render and painting of a face view enlarged side by side with a pixel grid, to read off moved features: marks_view.py <view> x0 y0 x1 y1 [k]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; v = sys.argv[1]; b = tuple(map(int, sys.argv[2:6])); k = float(sys.argv[6]) if len(sys.argv) > 6 else 2.4; W, H = round((b[2] - b[0]) * k), round((b[3] - b[1]) * k); o = Image.new('RGB', (2 * W + 8, H))
for i, f in enumerate((P / f'work/repaint/face_{v}.png', P / f'references_repaint/face_{v}.png')):
    im = Image.open(f).convert('RGB').resize((1254, 1254), 1).crop(b).resize((W, H), 1); d = ImageDraw.Draw(im)
    for x in range((b[0] // 25 + 1) * 25, b[2], 25): d.line([((x - b[0]) * k, 0), ((x - b[0]) * k, H)], fill=(255, 255, 0) if x % 100 == 0 else (90, 140, 200), width=1); d.text(((x - b[0]) * k + 2, 2), str(x), fill=(255, 255, 0))
    for y in range((b[1] // 25 + 1) * 25, b[3], 25): d.line([(0, (y - b[1]) * k), (W, (y - b[1]) * k)], fill=(255, 255, 0) if y % 100 == 0 else (90, 140, 200), width=1); d.text((2, (y - b[1]) * k + 2), str(y), fill=(255, 255, 0))
    o.paste(im, (i * (W + 8), 0))
o.save(P / f'work/tmp/marks_{v}.png')
