"""girlb's dark leather doll (branch mm6-doll-heads, before the MM6 outfits) with a half-orc's skin.

usage: python doll_green.py <out dir> [tone of green.py]     # source/girlb_layers -> <out dir>/grlb*.png

The arms are bare: all of an arm layer is skin. On the body the outfit is cut out by hand (OUTFIT), because her leather
has the hue of a shaded skin; gold and grey trims beside the skin are told by their colour.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

TONES = {'npc0604': (128, 131, 75), 'npc7020': (150, 135, 92), 'middle': (138, 134, 82)}
WEIGHT = np.array([0.299, 0.587, 0.114])
SKIN = np.array([192.0, 128.0, 95.0])  # girlb's lit skin
# column, row in the body layer
OUTFIT = [
    [(10, 147), (17, 137), (38, 127), (36, 118), (35, 112), (49, 110), (50, 125), (48, 150), (46, 178),
     (28, 192), (6, 167)],
    [(90, 102), (101, 106), (82, 116), (69, 125), (83, 136), (101, 142), (104, 151), (110, 157), (133, 144), (142, 158),
     (120, 173), (112, 164), (100, 186), (70, 187), (52, 182), (47, 165), (48, 148), (56, 132), (72, 114)],
    [(20, 228), (26, 229), (40, 243), (54, 258), (57, 240), (60, 222), (66, 212), (76, 204), (90, 199), (112, 222),
     (128, 262), (166, 262), (166, 594), (0, 594), (0, 228)]]


def outfit(shape):
    mask = Image.new('L', (shape[1] * 8, shape[0] * 8))
    for area in OUTFIT:
        ImageDraw.Draw(mask).polygon([(x * 8, y * 8) for x, y in area], fill=255)
    return np.asarray(mask.resize((shape[1], shape[0]), Image.BOX)) / 255


def main():
    out = Path(sys.argv[1])
    tone = np.array(TONES[sys.argv[2] if len(sys.argv) > 2 else 'middle'], float)
    tone /= tone @ WEIGHT
    out.mkdir(parents=True, exist_ok=True)
    for path in sorted(Path('source/girlb_layers').glob('grlb*.png')):
        a = np.asarray(Image.open(path).convert('RGBA')).astype(float)
        solid = a[..., 3] > 0
        light = a[..., :3] @ WEIGHT
        share = solid.astype(float)
        if path.stem == 'grlbbod':
            cloth = outfit(solid.shape)
            r, g, b = (ndimage.gaussian_filter(a[..., c], 0.6) for c in range(3))
            pink, ratio = (r - g) / np.maximum(g - b, 2), (r - b) / np.maximum(r, 1)
            # skin that shines between outline and trim: one or two pixels inside the outline
            rim = (pink > 0.95) & (ratio < 0.52) & (light > 80) & (ndimage.distance_transform_edt(cloth > 0.5) < 3.2)
            cloth = np.where(rim, 0, cloth)
            share = (1 - cloth) * np.clip((pink - 0.62) / 0.3, 0, 1) * np.clip((ratio - 0.17) / 0.08, 0, 1) * solid
            # darker, less orange leather: boots and belt come nearer to the trousers; gold keeps its light
            leather = np.clip(((r - g) / np.maximum(r, 1) - 0.30) / 0.10, 0, 1) * cloth
            brown = light[..., None] * 0.35 + a[..., :3] * 0.65
            a[..., :3] += (brown * 0.74 - a[..., :3]) * leather[..., None]
        own = a[..., :3] / np.maximum(light, 1)[..., None] / (SKIN / (SKIN @ WEIGHT))
        green = light[..., None] * 0.80 * tone * own.clip(0.3, 3) ** 0.45
        a[..., :3] = np.where(share[..., None] > 0, a[..., :3] * (1 - share[..., None]) + green * share[..., None],
                              a[..., :3])
        if path.stem == 'grlbbod':
            # what is still rosy beside the skin: half skin, half trim; it takes the hue of the green skin
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            rosy = np.clip(((r - g) / np.maximum(r, 1) - 0.10) / 0.10, 0, 1) * np.clip(
                1.6 - (g - b) / np.maximum(r - g, 1) * 1.6, 0, 1) * np.clip((light - 60) / 30, 0, 1)
            rosy *= (ndimage.distance_transform_edt(share < 0.5) < 3.0) & (np.arange(len(a)) > 100)[:, None]
            a[..., :3] += ((a[..., :3] @ WEIGHT)[..., None] * tone - a[..., :3]) * rosy[..., None]
        Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out / path.name)


if __name__ == '__main__':
    main()
