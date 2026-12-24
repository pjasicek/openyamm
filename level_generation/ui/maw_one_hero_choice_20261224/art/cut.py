"""Cuts the painted emblems (raw/<name>_<a|b>.png, flat magenta ground) to ../assets/emblem_<name>_<a|b>.png with alpha,
and copies the chosen candidate to emblem_<name>.png. Usage: cut.py <solo choice> <lone choice>   (a or b)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'assets'
for name, choice in zip(('solo', 'lone'), sys.argv[1:3]):
    for letter in 'ab':
        rgb = np.asarray(Image.open(HERE / 'raw' / f'{name}_{letter}.png').convert('RGB')).astype(float)
        # How magenta a pixel is: both red and blue above green.
        key = np.clip((np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]) / 255, 0, 1)
        alpha = np.clip((0.72 - key) / 0.5, 0, 1)
        spill = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]
        edge = (alpha < 1) & (spill > 0)
        for channel in (0, 2):
            rgb[..., channel] = np.where(edge, np.minimum(rgb[..., channel], rgb[..., 1] + 12), rgb[..., channel])
        image = Image.fromarray(np.dstack([rgb, alpha * 255]).round().astype('uint8'), 'RGBA')
        image = image.crop(Image.fromarray((alpha > 0.5).astype('uint8') * 255).getbbox())
        side = max(image.size) + 8
        square = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        square.paste(image, ((side - image.width) // 2, (side - image.height) // 2))
        square = square.resize((320, 320), Image.LANCZOS)
        square.save(OUT / f'emblem_{name}_{letter}.png')
        if letter == choice:
            square.save(OUT / f'emblem_{name}.png')
        print(name, letter, image.size)
