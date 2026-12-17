from pathlib import Path
from PIL import Image

NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
OUT = Path(__file__).parent

tiles = []
for f in ['xm1207/attack/xm1207ac2.png', 'xm1206/attack/xm1206ac2.png', 'xm1207/stand/xm1207sa2.png']:
    p = NATIVE / f
    if not p.exists():
        print('missing', f)
        continue
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tiles.append(bg.resize((im.size[0] * 3, im.size[1] * 3), Image.NEAREST))
w = sum(t.size[0] for t in tiles) + 20 * len(tiles)
h = max(t.size[1] for t in tiles)
sheet = Image.new('RGBA', (w, h), (60, 60, 60, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.size[0] + 20
sheet.save(OUT / 'native_full_x3.png')
print(sheet.size)
