"""girld's 56 portrait frames from face_paint.py's paintings: work/girld_face/paint/qNN.png -> new/girldNN.png.

usage: python girld/frames.py [frame ...]

Frame 01 is master.png (the chosen s85_2). Every painting is laid over its original frame (scale, turn and shift by
edges), its backdrop grey is replaced by the nearest hair or skin so no rim shows, and its overall tone is brought to
the master's (not the ill frames in COLOURED). Alpha is the original's; frame 12 (stone) stays as it was.
"""
import io
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

W = Path('work/girld_face')
ORIGINALS = 'af2c7d2df5'  # the commit with the original frames
COLOURED = (8, 9, 11, 54)
EYES = ((250, 450, 82, 46), (470, 440, 82, 46))  # x, y and radii in the 708x948 picture
START = {36: (0, -290)}  # Qwen painted the half hidden head whole and higher up
EYES_FROM = {18: 16}  # Qwen would not turn 18's eyes to the right; 16 has the same gaze

SQUEEZED = (53, 54)  # Qwen opens the squeezed eyes every time: they come from the original in the new skin colours


def read(i):
    blob = subprocess.run(['git', 'show', f'{ORIGINALS}:assets_dev/engine/icons_x2/girld{i:02}.png'],
                          capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(blob)).convert('RGBA')).astype(float)


def edges(picture):
    grey = np.asarray(picture.convert('L')).astype(float)
    return ndimage.gaussian_filter(ndimage.gaussian_gradient_magnitude(grey, 4), 3)[::3, ::3]


def warp(image, p, scale=1, mode='nearest'):
    turn = np.array([[p[0] * np.cos(p[4]), -np.sin(p[4])], [np.sin(p[4]), p[1] * np.cos(p[4])]])
    middle = np.array(image.shape) / 2  # turned about the middle
    return ndimage.affine_transform(image, turn, middle - turn @ middle + np.array([p[3], p[2]]) * scale, order=1,
                                    mode=mode)


def without_backdrop(pixels):
    grey = ndimage.binary_opening(np.abs(pixels - 128).max(2) < 16, iterations=2)
    border = np.zeros(grey.shape, bool)
    border[0], border[:, 0], border[:, -1] = True, True, True
    outside = ndimage.binary_propagation(border & grey, mask=grey)
    near = ndimage.distance_transform_edt(ndimage.binary_dilation(outside, iterations=9), return_distances=False,
                                          return_indices=True)
    return pixels[near[0], near[1]]


def register(painting, original, spare, first=(0, 0)):
    goal, edge = edges(original), edges(painting)
    rgb = np.asarray(original.convert('RGB')).astype(float)[::3, ::3]
    inside = ndimage.binary_erosion(np.abs(rgb - 128).max(2) > 12, iterations=8)

    def cost(p):
        return -np.corrcoef(warp(edge, p, 1 / 3)[inside], goal[inside])[0, 1]

    best = None
    for dx in (-10, 0, 10):
        for dy in (-10, 0, 10):
            start = np.array([1, 1, dx + first[0], dy + first[1], 0], float)
            simplex = [start] + [start + step for step in np.diag([0.04, 0.04, 10, 10, 0.05])]
            found = optimize.minimize(cost, start, method='Nelder-Mead',
                                      options=dict(initial_simplex=simplex, xatol=1e-3, fatol=1e-4, maxiter=200))
            if best is None or found.fun < best.fun:
                best = found
    pixels = without_backdrop(np.asarray(painting).astype(float))
    pixels = np.dstack([warp(pixels[..., c], best.x) for c in range(3)])
    # what lay outside the painting (hair at the border) comes from the toned original
    known = np.zeros((948, 708))
    known[3:-3, 3:-3] = 1
    share = np.clip(ndimage.gaussian_filter(warp(known, best.x, mode='constant'), 5) * 2 - 1, 0, 1)[..., None]
    return pixels * share + without_backdrop(spare) * (1 - share), -best.fun


def toned(i):
    """The original frame with only its skin colours moved to s85_2's."""
    return np.asarray(Image.open(W / f'n{i:02}.png').convert('RGB').resize((708, 948))).astype(float)


def painted(i):
    painting = Image.open(W / f'paint/q{i:02}.png').convert('RGB').resize((708, 948), Image.LANCZOS)
    return register(painting, Image.open(W / f'in{i:02}.png').convert('RGB'),
                    toned(i), START.get(i, (0, 0)))


def with_eyes(pixels, i, other):
    """The eyes of another frame's painting, moved by the shift between the two original frames."""
    if other == i:
        return blend_eyes(pixels, toned(i), 14, 1.25)
    box = (slice(330, 560), slice(120, 600))
    a, b = (np.asarray(Image.open(W / f'in{n:02}.png').convert('L')).astype(float) for n in (i, other))
    shifts = [(np.corrcoef(a[box].ravel(), np.roll(b, (dy, dx), (0, 1))[box].ravel())[0, 1], dy, dx)
              for dy in range(-30, 31, 3) for dx in range(-30, 31, 3)]
    _, dy, dx = max(shifts)
    return blend_eyes(pixels, np.roll(painted(other)[0], (dy, dx), (0, 1)), 0, 1)


def blend_eyes(pixels, eyes, lower, wider):
    yy, xx = np.mgrid[0:948, 0:708]
    for x, y, rx, ry in EYES:
        away = np.hypot((xx - x) / (rx * wider), (yy - y - lower) / (ry * wider))
        rim = (away > 0.9) & (away < 1.1)
        share = np.clip((1.05 - away) / 0.3, 0, 1)[..., None]
        pixels = pixels + (eyes * (pixels[rim].mean(0) / eyes[rim].mean(0)) - pixels) * share
    return pixels


def small(pixels):
    image = Image.fromarray(pixels.round().clip(0, 255).astype(np.uint8))
    return np.asarray(image.resize((118, 158), Image.LANCZOS)).astype(float)


def frame(i):
    original = read(i)
    if i == 12:
        return i, 1.0, original
    master = small(without_backdrop(np.asarray(Image.open(W / 'master.png').convert('RGB')).astype(float)))
    if i == 1:
        return i, 1.0, np.dstack([master, original[..., 3]])
    pixels, fit = painted(i)
    if i in EYES_FROM or i in SQUEEZED:
        pixels = with_eyes(pixels, i, EYES_FROM.get(i, i))
    pixels = small(pixels)
    if i == 8:  # poisoned: a third of the way from the painted green to pale skin (the user: less intense)
        green = np.clip((pixels[..., 1] - pixels[..., 0] + 14) / 14, 0, 1)[..., None]
        pale = pixels.mean(2, keepdims=True) * np.array([1.17, 1.02, 0.81])
        pixels = pixels + (pale - pixels) * 0.33 * ndimage.gaussian_filter(green, (1, 1, 0))
    if i not in COLOURED:
        solid, first = original[..., 3] > 128, read(1)[..., 3] > 128
        pixels *= np.clip(master[first].mean(0) / pixels[solid].mean(0), 0.88, 1.12)
    return i, fit, np.dstack([pixels, original[..., 3]])


if __name__ == '__main__':
    wanted = [int(v) for v in sys.argv[1:]] or range(1, 57)
    (W / 'new').mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for i, fit, picture in pool.map(frame, wanted):
            Image.fromarray(picture.round().clip(0, 255).astype(np.uint8), 'RGBA').save(W / f'new/girld{i:02}.png')
            print(f'{i:02} fit {fit:.3f}')
