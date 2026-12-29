"""The upper teeth of mouths that open only a little: python teeth.py <paintings dir> [frame ...]

qNN.png -> qNN.png; the painting as it came stays as rNN.png. In the wide open mouths Qwen paints the teeth after a
model (portrait_paint.py). Where the mouth opens only a little, the outer incisors shrank and the canines stood a fifth
closer together (89 to 93 pixels from tip to tip instead of 113): there the upper row is that of the model.
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SIZE = (708, 948)
DONOR = 'dolls/girlg/qwen_teeth.png'  # a painting of frame 07
MIDDLE, EDGE = 350.6, 640.6  # of the donor: between the two middle incisors, and their lower edge
# frame: middle x, lower edge y of the incisors, turn in degrees (clockwise), scale, outline of the open mouth
MOUTHS = {
    8: (352.3, 678.5, 0, 1,
        [(271, 680), (290, 674), (306, 668), (322, 662), (352, 661), (380, 661), (401, 666), (418, 672), (434, 678),
         (416, 682), (395, 685), (382, 688), (352, 691), (322, 688), (310, 686), (294, 685), (279, 682)]),
    21: (354.0, 678.5, 0, 1,
         [(250, 648), (280, 652), (300, 654), (322, 656), (340, 658), (354, 660), (370, 658), (385, 655), (400, 652),
          (420, 650), (440, 647), (457, 642), (440, 657), (424, 664), (418, 692), (290, 692), (286, 667), (270, 661)]),
    22: (350.3, 659.0, 0, 1,
         [(273, 670), (285, 667), (300, 661), (315, 656), (325, 652), (350, 652), (376, 652), (390, 657), (405, 663),
          (420, 667), (430, 670), (415, 672), (395, 674), (378, 677), (350, 679), (325, 677), (310, 675), (290, 673)]),
    23: (350.6, 672.5, 0, 1,
         [(270, 681), (290, 672), (303, 665), (315, 661), (325, 658), (350, 656), (375, 658), (395, 662), (410, 668),
          (423, 676), (415, 684), (405, 690), (398, 695), (385, 698), (350, 702), (310, 697), (290, 690), (275, 684)]),
}
DARK = {8: 0.5, 21: 0.35, 22: 0.5, 23: 0.5}  # how much darker the canines are than the middle incisors
# the canines of 02 are the measure: 12 pixels longer than the incisors, the donor's were 18
SHORT = {8: 1.5, 21: 2.2, 22: 1.5, 23: 1.5}  # 21: she bites her lip, there they are shorter still


def picture(path):
    return np.asarray(Image.open(path).convert('RGB').resize(SIZE, Image.LANCZOS)).astype(float)


def row_of_teeth(pixels):
    """Teeth and gums of the donor's upper jaw, how far they cover what lies behind."""
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]]
    light = pixels.mean(2)
    # rows down to which the upper jaw can reach: the canines 659, the others 641, the back teeth 635
    aside = np.abs(columns - MIDDLE)
    reach = np.where(np.abs(aside - 57) < 10, 661, np.where(aside < 50, 643, 637))
    teeth = (light > 80) & (rows > 600) & (rows < reach) & (aside < 97)
    teeth = ndimage.binary_opening(teeth, iterations=1)
    lowest = np.where(teeth.any(0), SIZE[1] - 1 - teeth[::-1].argmax(0), 0)
    jaw = (rows <= lowest) & (rows > 604) & (teeth | (rows < 630))
    return ndimage.gaussian_filter(jaw.astype(float), 0.7)


def fitted(target, donor, jaw, i):
    x, y, turn, scale, outline = MOUTHS[i]
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]].astype(float)
    u, v, angle = columns - x, rows - y, np.radians(turn)
    across, down = u * np.cos(angle) + v * np.sin(angle), v * np.cos(angle) - u * np.sin(angle)
    at = [EDGE + np.where(down > 0, SHORT.get(i, 1), 1) * down / scale, MIDDLE + across / scale]
    take = lambda layer: ndimage.map_coordinates(layer, at, order=1, mode='nearest')
    mask = Image.new('L', (SIZE[0] * 4, SIZE[1] * 4))
    ImageDraw.Draw(mask).polygon([(4 * a, 4 * b) for a, b in outline], fill=255)
    inside = np.asarray(mask.resize(SIZE, Image.LANCZOS)).astype(float) / 255
    share = take(jaw) * ndimage.gaussian_filter(inside, 0.8)
    teeth = np.dstack([take(donor[..., c]) for c in range(3)])
    # the light of the two middle incisors that were painted here, the colour stays that of the other mouths
    middle = (np.abs(across) < 24 * scale) & (np.abs(down + 4 * scale) < 3 * scale) & (inside > 0.9)
    teeth *= np.median(target[middle].mean(1)) / np.median(teeth[middle].mean(1))
    # the upper lip throws its shadow on the teeth, and the corners of the mouth are dark
    below = ndimage.distance_transform_edt(np.cumsum(inside > 0.5, 0) > 0)
    side = np.clip((np.abs(across) / scale - 26) / 50, 0, 1)
    teeth *= (np.clip(0.5 + below / 18, 0, 1) * (1 - DARK[i] * side))[..., None]
    return target + (teeth - target) * share[..., None]


def main():
    folder = Path(sys.argv[1])
    donor = picture(DONOR)
    jaw = row_of_teeth(donor)
    for i in [int(v) for v in sys.argv[2:]] or MOUTHS:
        raw, done = folder / f'r{i:02}.png', folder / f'q{i:02}.png'
        if not raw.exists():  # delete it after painting the frame anew
            shutil.copy2(done, raw)
        Image.fromarray(fitted(picture(raw), donor, jaw, i).round().clip(0, 255).astype(np.uint8)).save(done)


if __name__ == '__main__':
    main()
