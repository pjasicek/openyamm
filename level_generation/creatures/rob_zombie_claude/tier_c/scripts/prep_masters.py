"""Upload copies of the five passed body masters in tier_c/requests/masters/: the red fleck on the shirt in 02_back.png
(x 610-632, y 465-495, round-2 reviews) repainted from the surrounding shirt (each pixel of the box takes a pixel
mirrored from just outside the box, row by row, then a 1 px blur at the box edge), RGB zeroed under alpha 0.
Also writes review/masters_fleck.png (before / after crops, x4). Usage: python3 prep_masters.py"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

C = Path(__file__).resolve().parents[1]
SRC = C.parent / 'references_hd'
OUT = C / 'requests' / 'masters'
OUT.mkdir(parents=True, exist_ok=True)
for name in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    im = np.array(Image.open(SRC / f'{name}.png').convert('RGBA'))
    before = im.copy()
    if name == '02_back':
        x0, x1, y0, y1 = 606, 636, 461, 499
        box = im[y0:y1, x0:x1, :3].astype(np.float32)
        red = (box[..., 0] > box[..., 1] * 1.6) & (box[..., 0] > 70)
        # source: the shirt band left of the box, mirrored, blended with the band right of the box
        w = x1 - x0
        left = im[y0:y1, x0 - w:x0, :3][:, ::-1].astype(np.float32)
        right = im[y0:y1, x1:x1 + w, :3][:, ::-1].astype(np.float32)
        t = np.linspace(0, 1, w)[None, :, None]
        fill = left * (1 - t) + right * t
        im[y0:y1, x0:x1, :3] = fill.round().astype(np.uint8)
        soft = Image.fromarray(im[y0 - 3:y1 + 3, x0 - 3:x1 + 3, :3]).filter(ImageFilter.GaussianBlur(0.8))
        edge = np.zeros((y1 - y0 + 6, x1 - x0 + 6), bool)
        edge[:5, :] = edge[-5:, :] = True
        edge[:, :5] = edge[:, -5:] = True
        im[y0 - 3:y1 + 3, x0 - 3:x1 + 3, :3][edge] = np.array(soft)[edge]
        print('fleck: red pixels in the box before', int(red.sum()))
        crop = lambda a: Image.fromarray(a[y0 - 40:y1 + 40, x0 - 40:x1 + 40, :3]).resize(((x1 - x0 + 80) * 4, (y1 - y0 + 80) * 4), Image.NEAREST)
        sheet = Image.new('RGB', ((x1 - x0 + 80) * 8 + 10, (y1 - y0 + 80) * 4))
        sheet.paste(crop(before), (0, 0))
        sheet.paste(crop(im), ((x1 - x0 + 80) * 4 + 10, 0))
        sheet.save(C / 'review' / 'masters_fleck.png')
    im[im[..., 3] == 0, :3] = 0
    Image.fromarray(im).save(OUT / f'{name}.png')
    print(name, im.shape, 'alpha0', int((im[..., 3] == 0).sum()))
