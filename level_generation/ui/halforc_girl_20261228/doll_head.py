"""The half-orc's portrait as the head of girlb's leather doll.

usage: python doll_head.py in <layer dir> <out.png>      # 960 x 1320 picture of head and shoulders for Qwen
       python doll_head.py on <layer dir> <in.png> <painted.png> <out body.png>    # prompts/doll_neck.txt painted
The picture shows columns 13.3-120 and rows 0-146.7 of the body layer at nine times the size (as head_in.py).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

STEP, X0 = 9, 40 / 3
EYES, SCALE = (351.6, 438.0), 0.565 * 9 / 6   # the master's, its pixels in the picture
ONTO = (449.0, 477.0)                         # between the eyes of girlb's doll in the picture
GREY = 128.0


def matte(a):
    """Cover and colours of the master without its backdrop."""
    ground = np.median(a[:120, :60].reshape(-1, 3), 0)
    far = np.abs(a - ground).max(2)
    plain = ndimage.binary_opening(far < 30, iterations=2)
    parts, _ = ndimage.label(plain)
    border = np.unique(np.concatenate([parts[:, 0], parts[:, -1], parts[0]]))
    outside = np.isin(parts, border[border > 0])
    cover = ndimage.gaussian_filter((~ndimage.binary_dilation(outside, iterations=2)).astype(float), 1.0)
    near = ndimage.distance_transform_edt(cover < 0.97, return_distances=False, return_indices=True)
    return cover, a[near[0], near[1]]


def cut(picture, near_grey):
    """Colours continued past the outline, and the cover of head and shoulders, of a picture on plain grey."""
    ground = np.median(picture[:60].reshape(-1, 3), 0)
    plain = (np.abs(picture - ground).max(2) < near_grey) & (np.ptp(picture, 2) < 20)
    plain = ndimage.binary_opening(plain, iterations=2)
    parts, _ = ndimage.label(plain)
    border = np.unique(np.concatenate([parts[0], parts[:, 0], parts[:900, -1]]))
    outside = np.isin(parts, border[border > 0])
    near = ndimage.distance_transform_edt(ndimage.binary_dilation(outside, iterations=8), return_distances=False,
                                          return_indices=True)
    return picture[near[0], near[1]], ndimage.binary_opening(~outside, iterations=3).astype(float)[..., None]


def lay_on():
    """The painted neck and braids with the portrait's own face onto the body layer."""
    sys.path.insert(0, '../mm6_doll_heads_20261219')
    import head_on
    layers, source, painted, out = Path(sys.argv[2]), *sys.argv[3:6]
    load = lambda p: np.asarray(Image.open(p).convert('RGB').resize((960, 1320), Image.LANCZOS)).astype(float)
    goal, real = load(source), load(painted)
    yy, xx = np.mgrid[:440, :320]
    seen = (yy > 45) & (yy < 270) & (xx > 55) & (xx < 245)
    p = head_on.fit(real, goal, seen)
    colour, cover = (np.dstack([head_on.warp(q[..., c], p) for c in range(q.shape[2])]) for q in cut(real, 26))
    own, crown = cut(goal, 8)
    yy, xx = np.mgrid[:1320, :960].astype(float)
    row, column = yy / STEP, xx / STEP + X0
    # her face as chosen, not as painted again
    face = np.clip((1 - np.hypot((xx - ONTO[0]) / 158, (yy - ONTO[1] - 58) / 262)) / 0.10, 0, 1)[..., None]
    # as well the hair above the brows, with the repaired parting
    face = np.maximum(face, np.clip((440 - yy) / 40, 0, 1)[..., None])
    colour = colour * (1 - face) + own * face
    cover = cover * (1 - face) + crown * face
    # dark braids over shoulders and straps
    dark = (colour.max(2) < 92) & (np.ptp(colour, 2) < 34)
    zone = (row > 90) & (row < 134) & (((column > 28) & (column < 56)) | ((column > 78) & (column < 104)))
    braids = ndimage.binary_closing(dark & zone, iterations=5)
    braids = ndimage.binary_opening(ndimage.binary_dilation(braids, iterations=3), iterations=6)
    parts, count = ndimage.label(braids | (row < 91))
    braids = (parts == parts[0, 0]) & (row > 90)
    collar = np.interp(column, [30, 40, 46, 51, 57, 63, 80, 86, 92, 100],
                       [104, 108, 114, 114, 109, 105, 101, 100, 99, 98])
    share = np.maximum(np.clip((collar - row) / 5, 0, 1), ndimage.gaussian_filter(braids.astype(float), 3))
    cells = lambda q: q[:146 * STEP, 6:6 + 105 * STEP].reshape(146, STEP, 105, STEP, -1).mean((1, 3))
    # the picture's column 6 is the body's column 14
    small, part, amount = cells(colour), cells(cover)[..., 0], cells(share[..., None])[..., 0]
    body = np.asarray(Image.open(layers / 'grlbbod.png').convert('RGBA')).astype(float)
    old = body[:146, 14:119]
    skin = lambda q: (q[..., 1] - q[..., 2] > 22) & (q[..., 1] > 70)
    level, where = np.arange(146)[:, None], np.arange(105)[None]
    spot = (level > 97) & (level < 112) & (where > 42) & (where < 62)
    both = spot & skin(small) & skin(old)
    gain = np.median(old[both][:, :3], 0) / np.median(small[both], 0)
    print('gain', gain.round(2), both.sum())
    fade = np.clip((level - 84) / 12, 0, 1) * ndimage.gaussian_filter(skin(small).astype(float), 1)
    small = small * (1 + (gain.clip(0.75, 1.3) - 1) * fade[..., None])
    result = old.copy()
    result[..., :3] = old[..., :3] * (1 - amount[..., None]) + small * amount[..., None]
    solid = np.where(part < 0.12, 0, part) * 255
    result[..., 3] = old[..., 3] * (1 - amount) + np.where(amount > 0, solid, 0) * amount
    result[..., 3] = np.where((old[..., 3] > 250) & (level > 101), 255, result[..., 3])
    body[:146, 14:119] = result
    outside_picture = body[:100].copy()
    outside_picture[:, 14:119] = 0
    body[:100] -= outside_picture
    body[body[..., 3] < 1] = 0
    # no half transparent pixels inside the figure
    inside = ndimage.binary_erosion(body[..., 3] > 0) & (ndimage.minimum_filter(
        np.where(body[..., 3] < 200, 255, body[..., 3]), footprint=ndimage.generate_binary_structure(2, 1)) > 200)
    solid = ndimage.binary_opening(ndimage.binary_closing(body[..., 3] > 200, iterations=2), iterations=1)
    body[..., 3] = np.where(inside & ndimage.binary_erosion(solid), 255, body[..., 3])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(body.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out)


def main():
    layers, out = Path(sys.argv[2]), sys.argv[3]
    master = np.asarray(Image.open('source/portrait_master.png').convert('RGB')).astype(float)
    cover, solid = matte(master)
    body = Image.open(layers / 'grlbbod.png').convert('RGBA')
    big = np.asarray(body.resize((960, 1320), Image.LANCZOS, box=(X0, 0, 120, 440 / 3))).astype(float)
    colour, alpha = big[..., :3], big[..., 3] / 255
    yy, xx = np.mgrid[:1320, :960].astype(float)
    # girlb's own head and bob go: everything above her collar outside the neck
    row, column = yy / STEP, xx / STEP + X0
    neck = (np.abs(column - 67) < 13.5) & (row > 84)
    collar = np.interp(column, [30, 44, 52, 56, 80, 86, 92, 100], [120, 111, 104, 100, 98, 100, 101, 104])
    alpha = np.where((row < collar) & ~neck, 0, alpha)
    base = colour * alpha[..., None] + GREY * (1 - alpha[..., None])
    at = [EYES[1] + (yy - ONTO[1]) / SCALE, EYES[0] + (xx - ONTO[0]) / SCALE]
    read = lambda q, **k: ndimage.map_coordinates(q, at, order=1, **k)
    head = np.dstack([read(solid[..., c], mode='nearest') for c in range(3)])
    share = read(cover, mode='constant')
    # her neck fades into the doll's between chin and collar, the braids go on until they pass behind the shoulders
    skin = (head[..., 1] > head[..., 2] * 1.25) & (head.mean(2) > 34) & (np.abs(column - 64) < 22) & (row > 84)
    skin = ndimage.gaussian_filter(ndimage.binary_opening(skin, iterations=4).astype(float), 5)
    low = np.clip((collar - 1.5 - row) / 7, 0, 1) * skin + np.clip((103 - row) / 1.5, 0, 1) * (1 - skin)
    share = share * np.where(row > 84, low, 1)
    behind = (row > 98) & (np.clip(alpha, 0, 1) > 0.5)
    share = np.where(behind, 0, share)
    result = base * (1 - share[..., None]) + head * share[..., None]
    Image.fromarray(result.round().clip(0, 255).astype(np.uint8)).save(out)


if __name__ == '__main__':
    lay_on() if sys.argv[1] == 'on' else main()
