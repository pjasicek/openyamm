"""Upscaled crops of Maestro's scimitar (xm1075) for the prop brief and the by-eye checks.
Writes references_hd/prop_scimitar/maestro_scimitar_crops.png: the hilt and blade from stand views 0-2 and two attack
frames, nearest x3 on a light grey card. Args: none."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAT = os.path.join(HERE, '..', 'rise_of_baa', 'native', 'xm1075')
OUT = os.path.join(HERE, 'references_hd', 'prop_scimitar')
os.makedirs(OUT, exist_ok=True)

# (file, box) boxes in native pixels around the scimitar
CROPS = [
    ('stand/xm1075sa0.png', None),
    ('stand/xm1075sa1.png', None),
    ('stand/xm1075sa2.png', None),
    ('attack/xm1075ab0.png', None),
    ('attack/xm1075ac0.png', None),
    ('attack/xm1075ae0.png', None),
]
tiles = []
for name, box in CROPS:
    im = Image.open(os.path.join(NAT, name)).convert('RGBA')
    if box:
        im = im.crop(box)
    im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    card = Image.new('RGBA', im.size, (200, 200, 200, 255))
    card.alpha_composite(im)
    tiles.append(card.convert('RGB'))
W = sum(t.width for t in tiles) + 10 * (len(tiles) - 1)
H = max(t.height for t in tiles)
sheet = Image.new('RGB', (W, H), (255, 255, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 10
sheet.save(os.path.join(OUT, 'maestro_scimitar_crops.png'))
print(sheet.size)
