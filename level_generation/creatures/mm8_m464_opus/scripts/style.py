"""Enlarged pieces of the masters as style pictures for the repaint: references_repaint/style/*.png"""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; H = P / 'references_hd'; O = P / 'references_repaint/style'
for n, f, b in (('jacket_front', '01_front', (355, 195, 665, 535)), ('jacket_side', '03_left', (395, 205, 615, 530)), ('jacket_back', '02_back', (360, 200, 660, 520)), ('stripe_top', '03_left', (430, 575, 610, 825)), ('stripe_low', '03_left', (430, 810, 610, 1065)), ('trousers', '01_front', (325, 500, 700, 1080)), ('sash', '01_front', (380, 500, 645, 625)), ('sleeve', '01_front', (135, 245, 400, 690)), ('hand', '03_left', (545, 615, 670, 800)), ('boot', '03_left', (375, 1040, 625, 1510)), ('boot_front', '01_front', (285, 1055, 430, 1520))):
    im = Image.open(H / f'{f}.png').convert('RGB').crop(b); k = 1000 / max(im.size); im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(O / f'{n}.png')
