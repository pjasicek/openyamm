import sys
from pathlib import Path
from PIL import Image

NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
OUT = Path(__file__).parent

frames = ['xm1207/attack/xm1207ac2.png', 'xm1207/attack/xm1207ad2.png', 'xm1207/attack/xm1207ac0.png',
          'xm1207/attack/xm1207ad0.png', 'xm1207/attack/xm1207aa2.png', 'xm1207/attack/xm1207ab2.png']
tiles = []
for f in frames:
    im = Image.open(NATIVE / f).convert('RGBA')
    bbox = im.getbbox()
    print(f, im.size, bbox)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tiles.append(bg.resize((im.size[0] * 4, im.size[1] * 4), Image.NEAREST))
w = sum(t.size[0] for t in tiles)
h = max(t.size[1] for t in tiles)
sheet = Image.new('RGBA', (w, h), (128, 128, 128, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.size[0]
sheet.save(OUT / 'native_x4.png')
