"""girlc's hair and girld's face taken from their own portraits (maintainer's review of PR #228, 2026-12-23).

usage: python portrait_heads.py <out dir>

Reads the two bodies as PR #228 delivered them (commit SOURCE) and the installed portraits, writes grlcbod.png and
grldbod.png. No image model: only the portraits' own pixels, resampled onto the doll's eyes.
- girlc: the portrait's head (dark brown, full hair) over the doll's; the doll's long locks below the chin take the
  portrait hair's colours by brightness rank.
- girld: the portrait's face from brow to chin inside the doll's hair and beads; its skin leans to the doll's light and
  tone, the jaw turns into shade and the neck gets a shadow under the chin. The alpha stays as it was.
Neither adds a pixel outside the outline of the MMMerge doll (commit OUTLINE), which the equipment art is fitted to.
"""
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parents[3]
ICONS = 'assets_dev/engine/icons_x2'
SOURCE = '85ccbb3f2e'
OUTLINE = '57ca766bf1'
WIDTH, HEIGHT = 166, 594
Y, X = np.mgrid[0:HEIGHT, 0:WIDTH].astype(float)


def pixels(image):
    return np.asarray(image.convert('RGBA')).astype(float)


def body_at(commit, name):
    blob = subprocess.run(['git', 'show', f'{commit}:{ICONS}/{name}.png'], cwd=REPO, capture_output=True,
                          check=True).stdout
    return pixels(Image.open(io.BytesIO(blob)))


def portrait_on_doll(name, scale, eyes, doll_eyes, samples=4):
    """Portrait frame 01 with its eye middle on the doll's, supersampled, straight alpha."""
    source = pixels(Image.open(REPO / ICONS / f'{name}01.png'))
    source[..., :3] *= source[..., 3:] / 255
    rows = (np.arange(HEIGHT * samples) + .5) / samples - .5
    columns = (np.arange(WIDTH * samples) + .5) / samples - .5
    at = np.meshgrid((rows - doll_eyes[1]) / scale + eyes[1], (columns - doll_eyes[0]) / scale + eyes[0],
                     indexing='ij')
    out = np.dstack([ndimage.map_coordinates(source[..., i], at, order=1, cval=0) for i in range(4)])
    out = out.reshape(HEIGHT, samples, WIDTH, samples, 4).mean((1, 3))
    colour = np.where(out[..., 3:] > 1, out[..., :3] * 255 / np.maximum(out[..., 3:], 1), 0)
    return np.dstack([colour, out[..., 3]]).clip(0, 255)


def over(base, top, mask):
    front = top[..., 3:] / 255 * mask[..., None]
    back = base[..., 3:] / 255 * (1 - front)
    alpha = front + back
    return np.dstack([(top[..., :3] * front + base[..., :3] * back) / np.maximum(alpha, 1e-6), alpha * 255])


def ramp(value, start, end):
    return np.clip((value - start) / (end - start), 0, 1)


def brightness(image):
    return image[..., :3] @ np.array([.299, .587, .114])


def girlc():
    body = body_at(SOURCE, 'grlcbod')
    head = portrait_on_doll('girlc', .60, (57.7, 74), (66.2, 60.6))
    red, green, blue = body[..., 0], body[..., 1], body[..., 2]
    auburn = ((red - blue) / np.maximum(red, 1) > .55) & (green < red * .62)
    hair = (body[..., 3] > 0) & (Y < 152) & (red >= green) & (green >= blue * .8) & (blue < 90)
    hair &= auburn | (brightness(body) < 45)
    hair &= ~((np.abs(X - 66) < 17) & (Y > 97))  # neck and neckline
    hair = ndimage.binary_opening(hair) | (hair & (Y < 100))
    soft = ndimage.gaussian_filter(hair.astype(float), .6)[..., None]

    # The portrait hair's colours from dark to light, given to the doll's locks by brightness rank.
    sample = (head[..., 3] > 250) & (brightness(head) < 150) & (Y < 85) & ((Y < 34) | (np.abs(X - 66) > 27))
    colours = head[sample][:, :3]
    colours = colours[np.argsort(brightness(colours))]
    steps = np.linspace(0, 1, 33)
    palette = np.array([colours[int(step * (len(colours) - 1) * .97)] for step in steps])
    palette = ndimage.gaussian_filter1d(palette, 2, axis=0)
    levels = np.sort(brightness(body)[hair])
    rank = np.interp(brightness(body), levels, np.linspace(0, 1, len(levels)))
    dark = np.dstack([np.interp(rank, steps, palette[:, i]) for i in range(3)])
    out = body.copy()
    out[..., :3] = body[..., :3] * (1 - soft) + dark * soft
    return over(out, head, 1 - ramp(Y, 84, 96))  # the portrait fades into the doll at the chin


def girld():
    body = body_at(SOURCE, 'grldbod')
    face = portrait_on_doll('girld', .57, (60, 75), (61.5, 48.7))
    half_width = np.interp(Y, [30, 48, 62, 70, 77, 82, 85.5, 87], [17, 21, 21.5, 20, 16.5, 11.5, 5.5, 0])
    inside = half_width - np.abs(X - 61.3)
    mask = ndimage.gaussian_filter(ramp(inside, -.4, 2.6) * ramp(Y, 31, 37), .6)
    zone = ((inside > 1) & (Y > 38)).astype(float)

    def light(image, sigma=9):
        weight = np.maximum(ndimage.gaussian_filter(zone, sigma), 1e-3)
        return np.dstack([ndimage.gaussian_filter(image[..., i] * zone, sigma) / weight for i in range(3)])

    face[..., :3] = (face[..., :3] * (light(body) / np.maximum(light(face), 1)) ** .8).clip(0, 255)
    face[..., :3] *= (1 - (1 - ramp(inside, 0, 6)) * .28 * ramp(Y, 60, 78))[..., None]
    out = over(body, face, mask)
    neck = np.exp(-np.maximum(Y - 85, 0) / 5.5) * (Y >= 82) * (1 - mask) * ramp(15 - np.abs(X - 61.5), 0, 5)
    skin = ((body[..., 0] > body[..., 2] * 1.35) & (body[..., 0] > 90)).astype(float)
    out[..., :3] *= (1 - .30 * neck * ndimage.gaussian_filter(skin, .7))[..., None]
    out[..., 3] = body[..., 3]
    return out


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for name, body in (('grlcbod', girlc()), ('grldbod', girld())):
        if name == 'grlcbod':
            body[(body_at(OUTLINE, name)[..., 3] == 0) & (body_at(SOURCE, name)[..., 3] == 0)] = 0
        Image.fromarray(body.round().clip(0, 255).astype(np.uint8), 'RGBA').save(folder / f'{name}.png')
        print(folder / f'{name}.png')


if __name__ == '__main__':
    main()
