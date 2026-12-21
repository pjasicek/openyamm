"""girlc's frames 43 and 52 put together from finished paintings (Qwen lowers a raised eyebrow as soon as she stops
smiling), laid on the master first, and 16 (bites her lip on one side) shaped from the master:
python girlc/blend.py <master> <paintings dir>
30 (face of seed 2, throat of 35) and 39 (between seed 1's 38 and 39, whose eye was too bloody) are mixed as well.
51 (doubtful) takes its eyebrows from two paintings and tilts the head. The other frames are seed 1, but 9 is seed 2;
the parts lie in <paintings dir>/s1 and s2."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
master_path, folder = sys.argv[1], Path(sys.argv[2])
sys.argv = ['portrait_frames.py', 'girlc']
import portrait_frames as frames  # noqa: E402  (needs the girl's name in sys.argv)

master = frames.painting(master_path)


def still(name):
    """The painting without its drift, as portrait_frames.py takes it back."""
    picture = frames.painting(folder / f'{name}.png')
    window = np.ones((316, 236), bool)
    window[95:260, 50:190] = False
    p, _ = frames.fit(frames.edges(picture), frames.edges(master), window, 1.0, 0.04, [(0, 0), (4, 0), (-4, 0)])
    return np.dstack([frames.warp(np.asarray(picture).astype(float)[..., c], p) for c in range(3)])


def share(lower, middle=None):
    """1 above the row (and right of the column), soft over the nose."""
    part = np.zeros(frames.SIZE[::-1])
    part[:lower, middle or 0:] = 1
    return ndimage.gaussian_filter(part, (22, 14))[..., None]


smirk, stern, pout = still('q48'), still('s1/q51'), still('q15')
for i, top, bottom in ((52, smirk, stern), (43, stern + (smirk - stern) * share(948, 357), pout)):
    picture = bottom + (top - bottom) * share(485)
    Image.fromarray(picture.clip(0, 255).astype(np.uint8)).save(folder / f'q{i:02}.png')


def bites(picture, row=577, column=357):
    """The lower lip drawn in under the upper one, most on the right side of the picture."""
    rows, columns = np.mgrid[:948, :708].astype(float)
    below, above = np.maximum(rows - row, 0), np.maximum(row - rows, 0)
    near = np.exp(-(np.abs(columns - column) / 84) ** 4)
    side = 0.45 + 0.55 / (1 + np.exp(-(columns - column) / 14))
    lower = 23 * side * (1 - np.exp(-below / 7)) * np.exp(-(np.maximum(below - 14, 0) / 38) ** 2)
    upper = 5 * (1 - np.exp(-above / 9)) * np.exp(-(np.maximum(above - 18, 0) / 22) ** 2)
    corner = 7 * np.exp(-((rows - row) / 18) ** 2 / 2 - ((columns - column - 66) / 24) ** 2 / 2)
    return np.dstack([ndimage.map_coordinates(picture[..., c], [rows + (lower - upper) * near + corner, columns],
                                              order=1, mode='nearest') for c in range(3)])


eyes = still('q14')
lips = bites(np.asarray(master).astype(float))
picture = lips + (eyes - lips) * share(470)
Image.fromarray(picture.clip(0, 255).astype(np.uint8)).save(folder / 'q16.png')


def raw(name):
    return np.asarray(frames.painting(folder / name)).astype(float)


def laid(name, other):
    """A painting without its drift against another one."""
    picture = frames.painting(folder / name)
    window = np.ones((316, 236), bool)
    p, _ = frames.fit(frames.edges(picture), frames.edges(frames.painting(folder / other)), window, 1.0, 0.04, [(0, 0)])
    return np.dstack([frames.warp(np.asarray(picture).astype(float)[..., c], p) for c in range(3)])


throat, proud = raw('q35.png'), raw('s2/q30.png')
hurt, worse = raw('s1/q38.png'), laid('s1/q39.png', 's1/q38.png')
rows, columns = np.mgrid[:948, :708]
face = np.clip((1 - np.hypot((columns - 345) / 235, (rows - 430) / 350)) * 6, 0, 1)[..., None]
for i, picture in ((30, throat + (proud - throat) * share(560)), (39, hurt + (worse - hurt) * 0.75 * face)):
    Image.fromarray(picture.clip(0, 255).astype(np.uint8)).save(folder / f'q{i}.png')

# 51, doubtful: one eyebrow asks, the other stays low, the head tilted a little like the original's
asks, worried = still('q46'), still('s1/q51b')
top = stern + (asks - stern) * share(948, 357) * 0.85
picture = worried + (top - worried) * share(470)
angle, size = np.radians(6), 1.06  # turned around the throat, as large as portrait_frames.py lays the others
back = np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]]) / size
centre, goal = np.array([600, 357]), np.array([622, 352])
picture = np.dstack([ndimage.affine_transform(picture[..., c], back, centre - back @ goal, order=1, mode='nearest')
                     for c in range(3)])
for name in ('q51.png', 's51.png'):
    Image.fromarray(picture.clip(0, 255).astype(np.uint8)).save(folder / name)
