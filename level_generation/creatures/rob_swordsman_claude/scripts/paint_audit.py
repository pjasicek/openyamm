"""Repaint coif and tabard leaks in the fixed atlas before generating regions. Run for a or b."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

P = Path(__file__).resolve().parents[1]
tier = sys.argv[1]
assert tier in ('a', 'b')
tex = P / 'textures' / f'rob_{tier}_fixed.png'
src = P / 'work/before_f5' / tex.name
xyz = np.load(P / json.loads((P / 'rob.json').read_text())['layout'])['xyz']
r = np.load(P / 'work/raster2048.npz')
tri = r['tri_id']
covered = tri >= 0
pos = (xyz[tri[covered]] * r['bary'][covered][:, :, None]).sum(1)
x, y, z = pos.T
# Restrict fills to the garment, even where an arm or leg touches it.
points, idx = np.unique(xyz.reshape(-1, 3).round(5), axis=0, return_inverse=True)
faces = idx.reshape(-1, 3)
edges = coo_matrix((np.ones(faces.size), (faces.ravel(), np.roll(faces, 1, axis=1).ravel())))
_, labels = connected_components(edges, directed=False)
part = labels[faces[tri[covered], 0]]
tabard = part == 4
assert 0.65 < y[tabard].min() < 0.67 and 1.39 < y[tabard].max() < 1.41
image = Image.open(src).convert('RGB')
out = np.array(image)
rgb = out[covered]
h, sat, value = np.asarray(image.convert('HSV'))[covered].astype(float).T / 255
h *= 360




head = (part == 7) | (part == 8)
if tier == 'a':
    ear = head & (abs(x) > .064) & (y > 1.409) & (y < 1.477) & (z > -.042) & (z < .009)
    for sign in (-1, 1):
        donor = head & (x * sign > .02) & (z < -.042) & (sat < .18)
        mask = ear & (x * sign > 0)
        uv = pos[:, 1:]
        _, nearest = cKDTree(uv[donor]).query(uv[mask] - [0, .053])
        rgb[mask] = rgb[donor][nearest]
else:
    trim = (h > 48) & (h < 176) & (sat > .10)
    visor = head & (z > .037) & (y > 1.427) & (y < 1.486)
    grey = (rgb @ [.21, .72, .07]).astype(np.uint8)
    steel = (head | (part == 6)) & trim & ~visor
    rgb[steel] = grey[steel, None]
    neck = tabard & (y > 1.29) & trim
    rgb[neck] = grey[neck, None]
    shoulder = tabard & (x < -.015) & (y > 1.21) & ((z < .088) | (y > 1.29))
    stain = shoulder & (sat > .17) & ~trim
    weave = tabard & (x < -.026) & (z < -.101) & (sat < .12) & (value > .5) & (y > 1.05)
    # Lay the back panel's weave over the shoulder, following its curvature.
    uv = np.stack((x, np.arctan2(y - 1.2, -z) * .116), axis=1)
    sample = uv[stain].copy()
    sample[:, 0] = -.12 + (sample[:, 0] + .12) % .079
    sample[:, 1] = -.09 + (sample[:, 1] + .09) % .095
    _, nearest = cKDTree(uv[weave]).query(sample)
    rgb[stain] = rgb[weave][nearest]
    stain = (part == 1) & (y > 1.13) & (h > 285) & (sat > .18)
    rgb[stain] = grey[stain, None]
    # The patch seen through the side opening belongs to the leg, not the skirt.
    right = (part == 2) & (x < 0) & (y > .62)
    mail = (part == 2) & (x < 0) & (y > .5) & (y < .665) & (sat < .12)
    repeat = pos[right].copy()
    repeat[:, 1] = .514 + (repeat[:, 1] - .514) % .142
    _, nearest = cKDTree(pos[mail]).query(repeat)
    rgb[right] = rgb[mail][nearest]

red = tier == 'b'
colour = ((h > 295) & (h < 355) if red else (h > 200) & (h < 260)) & (sat > .32)
side = x if red else -x
skirt = tabard & (y < .956) & (y > .65)
for sign, cloth in ((-1, (sat < .12) & (value > .48)), (1, colour)):
    half = skirt & (side * sign > .01)
    patch = half & ((abs(z) < .113) | (y < .705) | ((sign == -1) & colour))
    for front in (1, -1):
        spill = patch & (z * front >= 0) & ~cloth
        if spill.any():
            donor = half & cloth & (z * front > .084) & (abs(x) > .036)
            # Sample by height and distance around the skirt, preserving the weave.
            uv = np.stack((.15 * np.arctan2(abs(x), abs(z)), y), axis=1)
            sample = uv[spill].copy()
            sample[:, 0] = .043 + (sample[:, 0] - .043) % .083
            _, nearest = cKDTree(uv[donor]).query(sample)
            rgb[spill] = rgb[donor][nearest]
out[covered] = rgb
Image.fromarray(out).save(tex)
