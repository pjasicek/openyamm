"""Use the body paint across B's neck seam and restore A's rib contrast from the accepted master."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'rise_of_baa/scripts'))
from l6_headlib import Head


def fade(x, lo, hi):
    a = np.clip((x - lo) / (hi - lo), 0, 1)
    return a * a * (3 - 2 * a)


textures = project / 'textures'
head = Head('zombie')

# B's grey skin falls outside the shared warm skin detector. Use the same triangles across the cut.
body_b = np.array(Image.open(textures / 'rob_b_raw_graded.png'))
head_b = np.array(Image.open(textures / 'rob_head_b_raw_graded.png'))
size = len(head_b)
covered, positions = head.texel_pos(size)
neck = covered & (positions[..., 1] < 1.54)
samples, _ = head.body_samples(n=15)
distance, _ = cKDTree(samples).query(positions[neck])
weight = (1 - fade(distance, 0.005, 0.035))[:, None]
carried = head.carry(body_b, size)[neck]
assert (weight == 1).sum() > 1000 and (weight == 0).any()
head_b[neck] = np.rint(head_b[neck] * (1 - weight) + carried * weight)
Image.fromarray(head_b).save(textures / 'rob_head_b_raw_touched.png')

# Meshy's white bones and near-black cavities lost the warmer shading between the ribs.
body_a = np.array(Image.open(textures / 'rob_a_raw_graded.png'))
raster = np.load(project / 'work/raster2048.npz')
tri = raster['tri_id']
covered = tri >= 0
xyz = head.body['xyz'][tri[covered]]
x, y, z = (xyz * raster['bary'][covered, :, None]).sum(1).T
chest = fade(z, -0.035, 0.015) * fade(y, 1.045, 1.08) * (1 - fade(y, 1.40, 1.445))
chest *= 1 - fade(abs(x + 0.058), 0.10, 0.14)
pixels = body_a[covered].astype(float)
assert 50000 < (chest > 0.5).sum() < 300000
shade = 1 - fade(pixels.max(1), 15, 75)
bone = fade(pixels.min(1), 70, 155)
pixels += chest[:, None] * (shade[:, None] * [45, 23, 24] - bone[:, None] * [48, 57, 57])
body_a[covered] = np.clip(np.rint(pixels), 0, 255)
Image.fromarray(body_a).save(textures / 'rob_a_raw_graded.png')
