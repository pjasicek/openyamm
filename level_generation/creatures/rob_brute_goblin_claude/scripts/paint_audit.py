"""F5. Both tiers share a layout. Use B's bare hands and A's teeth, retaining each tier's colours."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

P = Path(__file__).resolve().parents[1]
src = P / 'work/before_f5'
xyz = np.load(P / json.loads((P / 'rob.json').read_text())['layout'])['xyz']
raster = np.load(P / 'work/raster2048.npz')
tri = raster['tri_id']
covered = tri >= 0
pos = (xyz[tri[covered]] * raster['bary'][covered][:, :, None]).sum(1)
x, y, z = pos.T
_, ids = np.unique(xyz.reshape(-1, 3).round(5), axis=0, return_inverse=True)
faces = ids.reshape(-1, 3)
edges = coo_matrix((np.ones(faces.size), (faces.ravel(), np.roll(faces, 1, axis=1).ravel())))
_, labels = connected_components(edges, directed=False)
part = labels[faces[tri[covered], 0]]
hands = (part == part[x.argmin()]) | (part == part[x.argmax()])
assert .60 < y[hands].min() < .61 and .82 < y[hands].max() < .84
assert (abs(x[hands]) > .33).all()
images = [np.array(Image.open(src / f'rob_{tier}_fixed.png').convert('RGB')) for tier in 'ab']
a, b = [im[covered] for im in images]
teeth = (abs(x) < .036) & (z > .116) & (y > 1.397) & (y < 1.424) & (a.min(1) > 102)
assert 750 < teeth.sum() < 1750
b[teeth] = a[teeth]
# Use the colour of the intact olive skin on the palm as the centre of the new range.
skin = hands & (a[:, 1] > .89 * a[:, 0]) & (a[:, 1] > 80)
gain = np.median(a[skin], axis=0) / np.median(b[skin], axis=0)
a[hands] = np.clip(b[hands] * gain, 0, 255)
for tier, image, rgb in zip('ab', images, (a, b)):
    image[covered] = rgb
    Image.fromarray(image).save(P / f'textures/rob_{tier}_fixed.png')
mask = np.zeros(covered.shape, bool)
mask[covered] = hands
np.save(P / 'work/audit_hands.npy', mask)
print(hands.sum(), 'hand texels', gain, teeth.sum(), 'tooth texels')
