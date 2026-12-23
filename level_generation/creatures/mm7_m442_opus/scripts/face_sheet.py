import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; k = 900 / .27 * .00037; R = []
for f, cx, cy in (('00_front', 667, 690), ('01_three_quarter', 0, 690), ('02_profile', 900, 690)):
    im = Image.open(P / f'references_head/{f}.png').convert('RGB'); w, h = im.size
    if not cx: cx = 760
    s = int(900 / k); c = im.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((900, 900)); R.append(c.transpose(Image.FLIP_LEFT_RIGHT) if f != '00_front' else c)
rows = [R] + [[Image.open(P / f'work/var/{n}/face.png').convert('RGB')] for n in sys.argv[1:]]; W = Image.new('RGB', (2700, 900 * len(rows)))
for i, r in enumerate(rows):
    x = 0
    for q in r: W.paste(q, (x, 900 * i)); x += q.width
    if i: ImageDraw.Draw(W).text((10, 900 * i + 10), sys.argv[i], fill=(255, 255, 0))
W.save(P / 'work/var/faces.png'); print('faces', W.size)
