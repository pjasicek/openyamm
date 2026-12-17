from pathlib import Path
from PIL import Image

NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
OUT = Path(__file__).parent

crops = {
    'ac2': ('xm1207/attack/xm1207ac2.png', (150, 0, 297, 140)),
    'ad2': ('xm1207/attack/xm1207ad2.png', (160, 0, 312, 140)),
    'ac0': ('xm1207/attack/xm1207ac0.png', (0, 0, 144, 140)),
    'ad0': ('xm1207/attack/xm1207ad0.png', (0, 0, 134, 140)),
}
tiles = []
for name, (f, box) in crops.items():
    im = Image.open(NATIVE / f).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.crop(box)
    tiles.append(c.resize((c.size[0] * 5, c.size[1] * 5), Image.NEAREST))
w = sum(t.size[0] for t in tiles) + 20 * len(tiles)
h = max(t.size[1] for t in tiles)
sheet = Image.new('RGBA', (w, h), (60, 60, 60, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.size[0] + 20
sheet.save(OUT / 'native_heads_x5.png')
print(sheet.size)
