"""Shorten a painted short sleeve on the body layer so that it stays inside the sleeves of worn armour.

usage: python sleeve_short.py <girlc|girld> <body.png> <out.png>

t runs along the upper arm from the shoulder (canvas 232,190) to the elbow (268,296), s across it toward the torso.
The sleeve is pushed together above its cuff, the cuff keeps its shape. The bare arm below it is girla's, whose body has
the same outline, in the doll's own skin colour; alpha stays. armour_sheet.py shows the result: the shortest mail
sleeve (item 1676) ends at about t 58.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

SHOULDER, ELBOW, ORIGIN = np.array([232.0, 190.0]), np.array([268.0, 296.0]), (120, 94)
ARM = '../../../assets_dev/engine/icons_x2/grlabod.png'
#         top, cuff (old t of its first and last row), how far the cuff moves up
SLEEVE = {'girld': (14, 62, 84, 26), 'girlc': (14, 44, 74, 12)}


def load(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(float)


def main():
    name, source, out = sys.argv[1:4]
    top, cuff, end, lift = SLEEVE[name]
    body, arm = load(source), load(ARM)
    yy, xx = np.mgrid[0:body.shape[0], 0:body.shape[1]].astype(float)
    X, Y = xx + ORIGIN[0], yy + ORIGIN[1]
    u = (ELBOW - SHOULDER) / np.hypot(*(ELBOW - SHOULDER))
    t = (X - SHOULDER[0]) * u[0] + (Y - SHOULDER[1]) * u[1]
    s = -(X - SHOULDER[0]) * u[1] + (Y - SHOULDER[1]) * u[0]

    def at(picture, along, across):
        x = SHOULDER[0] + along * u[0] - across * u[1] - ORIGIN[0]
        y = SHOULDER[1] + along * u[1] + across * u[0] - ORIGIN[1]
        return np.dstack([ndimage.map_coordinates(picture[..., c], [y, x], order=1, mode='nearest')
                          for c in range(3)])

    def skin(p):
        q = np.dstack([ndimage.gaussian_filter(p[..., c], 0.6) for c in range(3)])
        return (q[..., 0] - q[..., 2] > 38) & (q[..., 0] > 95) & (q[..., 0] - q[..., 2] < 0.62 * q[..., 0])

    # colours next to the outline are mixed with nothing: take the nearest inner ones before moving
    inner = ndimage.binary_erosion(body[..., 3] > 250, iterations=1)
    index = ndimage.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    full = np.dstack([body[index[0], index[1], c] for c in range(3)])
    old = np.interp(t, [0, top, cuff - lift, end - lift, 200], [0, top, cuff, end, 200 + lift])
    # the arm's outer edge lies elsewhere at the old place: fit the cloth to the new one
    steps, out_edge = np.arange(0, 108), []
    for k in steps:
        across = np.arange(0, 60, 0.25)
        x, y = SHOULDER[0] + k * u[0] + across * u[1] - ORIGIN[0], SHOULDER[1] + k * u[1] - across * u[0] - ORIGIN[1]
        seen = ndimage.map_coordinates(body[..., 3], [y, x], order=1, mode='constant') > 128
        out_edge.append(across[np.argmin(seen)])
    out_edge = ndimage.gaussian_filter1d(np.array(out_edge), 2)
    ratio = np.interp(old, steps, out_edge) / np.maximum(np.interp(t, steps, out_edge), 1)
    moved = at(full, old, np.where(s < 0, s * ratio, s))
    # girla's arm in this doll's skin colour, measured where both are bare
    bare = (t > end + 4) & (t < 104) & (np.abs(s) < 12) & (body[..., 3] > 250)
    own = arm[..., :3] * (np.median(body[bare][:, :3], 0) / np.median(arm[bare][:, :3], 0))
    keep = ndimage.binary_opening(skin(arm[..., :3]) & (arm[..., 3] > 200), iterations=1)
    index = ndimage.distance_transform_edt(~ndimage.binary_erosion(keep, iterations=1), return_distances=False,
                                           return_indices=True)
    own = np.dstack([own[index[0], index[1], c] for c in range(3)])
    # the arm's side of the armpit: girla's skin says where the arm ends, above it the sleeve's own edge
    limit = (ndimage.binary_dilation(keep, iterations=2) | (s < 0)) & (s < 44)
    cloth = np.where((old < end) & ~skin(moved), 1.0, 0.0) * (t < end - lift + 1)
    cloth = np.where(t < cuff - lift, 1.0, cloth)
    cloth = ndimage.gaussian_filter(cloth, 0.6)[..., None]
    shade = 1 - 0.28 * np.exp(-np.clip(t - (end - lift - 3), 0, 99) / 3.5)[..., None]  # the cuff's shadow
    result = moved * cloth + own * shade * (1 - cloth)
    weight = np.clip((t - top) / 5, 0, 1) * np.clip((end + 16 - t) / 14, 0, 1) * limit
    weight = ndimage.gaussian_filter(weight, 0.7)[..., None]
    body[..., :3] = body[..., :3] * (1 - weight) + result * weight
    if name == 'girld':  # the rest of the wide sleeve between arm and torso lies in the armpit's shadow
        behind = (xx > 100.5 + (yy - 140) * 0.41) & (yy > 128) & (yy < 176) & (s > 0) & (s < 44)
        behind = ndimage.gaussian_filter((behind & ~limit & (t > 34)).astype(float), 0.6)[..., None]
        shadow = np.array([44.0, 28.0, 22.0]) + 0.10 * body[..., :3]
        body[..., :3] = body[..., :3] * (1 - behind) + shadow * behind
    Image.fromarray(body.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out)


main()
