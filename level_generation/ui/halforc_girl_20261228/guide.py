"""MM7's goblin woman 7pc20 (frame 01) in the master's framing: 708 x 948, the eyes where girla's stand
-> work/guide.png"""
import numpy as np
from PIL import Image
from scipy import ndimage

SCALE, EYES, AT = 5.4, (59.5, 78.6), (351.6, 438.0)  # 7pc20's eyes are further apart than girla's
a = np.asarray(Image.open('../../../assets_dev/engine/icons_x2/7pc20-01.png').convert('RGBA')).astype(float)
solid = ndimage.binary_erosion(a[..., 3] > 200, iterations=1)
near = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
rgb, alpha = a[near[0], near[1], :3], a[..., 3:] / 255
yy, xx = np.mgrid[:948, :708].astype(float)
at = [EYES[1] + (yy - AT[1]) / SCALE, EYES[0] + (xx - AT[0]) / SCALE]
read = lambda q, mode: np.dstack([ndimage.map_coordinates(q[..., c], at, order=3, mode=mode)
                                  for c in range(q.shape[2])])
cover = np.clip(read(alpha, 'constant'), 0, 1)
out = read(rgb, 'nearest') * cover + 128 * (1 - cover)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save('work/guide.png')
