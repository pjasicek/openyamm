"""A doll's head with the face and hairline of its own portrait: input for prompts/photo_<name>.txt (qwen_edit.py).

usage: python head_in.py <girla|girlb|girlc> <out dir> [--doll] [--portrait <frame 01>]     # writes <name>_in.png
--doll leaves the doll's own head (girla: the user preferred its slimmer face to the portrait's)
--portrait takes another frame 01 than the installed one (the original painted portrait of 57ca766bf1)

The picture shows columns 13.3-120 and rows 0-146.7 of the body layer at nine times the size (as girld's
head_seed8_in.png). The numbers are the middle between the eyes and the eye distance, in the portrait and in the body.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ICONS = '../../../assets_dev/engine/icons_x2/'
#        eyes portrait, eyes doll picture, scale portrait -> doll, crown (top of the hair in the doll picture)
HEADS = {'girla': ('gra', (58.7, 73.7), (442, 467), 0.555 * 9, 160),
         'girlb': ('grb', (57.7, 76.0), (449, 477), 0.565 * 9, 145),
         'girlc': ('grc', (59.0, 74.5), (490, 492), 0.590 * 9, 160)}
GREY = (128, 128, 128, 255)


def flat(image):
    canvas = Image.new('RGBA', image.size, GREY)
    canvas.alpha_composite(image)
    return np.asarray(canvas.convert('RGB')).astype(float)


def main():
    name, out = sys.argv[1:3]
    layer, eyes, onto, scale, crown = HEADS[name]
    body = Image.open(f'{ICONS}{layer[:2]}l{layer[2]}bod.png').convert('RGBA')
    doll = flat(body.resize((960, 1320), Image.LANCZOS, box=(40 / 3, 0, 120, 440 / 3)))
    if '--doll' in sys.argv:
        Image.fromarray(doll.round().clip(0, 255).astype(np.uint8)).save(f'{out}/{name}_in.png')
        return
    source = sys.argv[sys.argv.index('--portrait') + 1] if '--portrait' in sys.argv else f'{ICONS}{name}01.png'
    portrait = Image.open(source).convert('RGBA')
    face, seen = flat(portrait), np.asarray(portrait)[..., 3] > 200
    seen = ndimage.binary_erosion(seen, iterations=1)
    yy, xx = np.mgrid[0:1320, 0:960].astype(float)
    # above the brows the portrait's crown is squeezed to the height the doll has
    top, start = np.flatnonzero(seen.any(1))[0], 14 * 9
    lift = onto[1] - yy
    own = (eyes[1] - top) * scale
    lift = np.where(lift > start, start + (lift - start) * (own - start) / (onto[1] - crown - start), lift)
    at_y, at_x = eyes[1] - lift / scale, eyes[0] + (xx - onto[0]) / scale
    laid = np.dstack([ndimage.map_coordinates(face[..., c], [at_y, at_x], order=3, mode='nearest') for c in range(3)])
    cover = ndimage.map_coordinates(seen.astype(float), [at_y, at_x], order=1, mode='constant')
    chin = np.hypot((xx - onto[0]) / 200, (yy - onto[1] - 65) / 262)
    share = cover * np.maximum(np.clip((1 - chin) / 0.08, 0, 1), np.clip((onto[1] + 190 - yy) / 90, 0, 1))
    share = ndimage.gaussian_filter(share, 4)[..., None]
    result = doll * (1 - share) + laid.clip(0, 255) * share
    Image.fromarray(result.round().astype(np.uint8)).save(f'{out}/{name}_in.png')


main()
