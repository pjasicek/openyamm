"""Install the half-orc woman into the game: python install.py [doll] [portraits]

doll       work/doll/final/grlb*.png (seven layers) as grlg*, the guild picture npc1589.png and row 91 of
           character_data.txt
portraits  frames/girlg01-56.png; afterwards cook the face atlas (README.md)
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[2] / 'assets_dev/engine'
ICONS, TABLE = ENGINE / 'icons_x2', ENGINE / 'data_tables/character_data.txt'
# girlb's row (41) with her own layers and faces: race 8 (half-orc), class and voice (34, 58) of MM7's woman 7pc20,
# whose hair and eyes she has; no World, as girle and girlf: the portrait picker's Custom list
ROW = ('91 1 34 58 1 x 60 -47 6backdol grlgbod none grlglhd grlglhu grlglho grlgrhb none grlglhu grlgrhd grlgrhu girlg '
       '0 0 1589 8').split() + ["MM6 girl 7, half-orc (girlb's leather doll and face, hair of 7pc20)", '']


def guild_picture():
    """126x146 as the other MM6 pictures: head and shoulders on the dark green backdrop in a black frame."""
    master = np.asarray(Image.open(HERE / 'source/portrait_master.png').convert('RGB')).astype(float)
    grey = np.median(master[:40, :60].reshape(-1, 3), 0)
    plain = ndimage.binary_opening((np.abs(master - grey).max(2) < 26) & (np.ptp(master, 2) < 20), iterations=2)
    border = np.zeros(plain.shape, bool)
    border[0], border[:, 0], border[:, -1] = True, True, True
    outside = ndimage.binary_propagation(border & plain, mask=plain)
    near = ndimage.distance_transform_edt(ndimage.binary_dilation(outside, iterations=5), return_distances=False,
                                          return_indices=True)
    head = ndimage.gaussian_filter((~ndimage.binary_dilation(outside, iterations=2)).astype(float), 1.5)[..., None]
    noise = np.random.default_rng(1)
    cloth = sum(ndimage.gaussian_filter(noise.normal(size=plain.shape), s) * s * 5 for s in (5, 11, 24))
    green = np.array([58, 84, 72]) + cloth[..., None] * [0.9, 1.0, 0.9]
    picture = master[near[0], near[1]] * head + green * (1 - head)
    small = Image.fromarray(picture.clip(0, 255).astype(np.uint8)).crop((0, 34, 708, 854))
    small = small.resize((126, 146), Image.LANCZOS)
    framed = np.asarray(small).copy()
    framed[:3], framed[-3:], framed[:, :3], framed[:, -3:] = 0, 0, 0, 0
    return Image.fromarray(framed)


def main():
    what = sys.argv[1:] or ['doll', 'portraits']
    if 'doll' in what:
        layers = sorted((HERE / 'work/doll/final').glob('grlb*.png'))
        assert len(layers) == 7, len(layers)
        for path in layers:
            shutil.copyfile(path, ICONS / path.name.replace('grlb', 'grlg'))
        guild_picture().save(ICONS / 'npc1589.png')
        lines = TABLE.read_bytes().decode('utf-8').split('\r\n')
        lines = [line for line in lines if not line.startswith('91\t')]
        lines.insert(1 + next(i for i, line in enumerate(lines) if line.startswith('90\t')), '\t'.join(ROW))
        TABLE.write_bytes('\r\n'.join(lines).encode('utf-8'))
    if 'portraits' in what:
        frames = sorted((HERE / 'frames').glob('girlg??.png'))
        assert len(frames) == 56, len(frames)
        for path in frames:
            shutil.copyfile(path, ICONS / path.name)


main()
