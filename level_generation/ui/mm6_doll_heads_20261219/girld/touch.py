"""girld's last pixels, after fill_holes.py (it takes arm skin into the blouse's edge above the sword arm).

usage: python girld/touch.py <layer dir>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

path = f'{sys.argv[1]}/grldbod.png'
body = np.asarray(Image.open(path).convert('RGBA')).copy()
yy, xx = np.mgrid[0:body.shape[0], 0:body.shape[1]]
X, Y = xx + 120, yy + 94  # canvas
warm = body[..., 0].astype(int) - body[..., 2]
cup = (X > 126) & (X < 139) & (Y > 256) & (Y < 274) & (body[..., 3] > 0)
near = ndimage.distance_transform_edt(~(cup & (warm < 15) & (body[..., 1] > 110)), return_distances=False,
                                      return_indices=True)
bad = cup & (warm > 18)
body[..., :3][bad] = body[near[0], near[1], :3][bad]
# the old outline is wider than the painted hair beside the plaits: cut it back to the hair (real_head.py's shape)
shape = Image.open('work/girld_orig/hair_shape.png')
shape = np.asarray(shape.resize((shape.width // 3, shape.height // 3), Image.BOX)).astype(float)  # canvas from (50, 94)
hair = (Y < 203) & (X < 220)
limit = np.full(body.shape[:2], 255.0)
limit[hair] = shape[Y[hair] - 94, X[hair] - 50]
body[..., 3] = np.minimum(body[..., 3], np.where(limit < 24, 0, limit)).round().astype(np.uint8)
Image.fromarray(body, 'RGBA').save(path)
