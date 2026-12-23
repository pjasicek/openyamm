"""Cut the skirt of a fitted pose-A painting at a straight hem row: below it the legs' tights.

usage: python girla_mm6/hem_cut.py <fitted.png> <mask_A.png> <hem row> <out.png>
Skirt pixels (red velvet, brown leather, gold) below the row and above the lowest skirt row take the colour of the
nearest tights pixel below the skirt; above the row a narrow band is left for Qwen to paint the hem.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

fitted, mask_path, hem, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
img = np.asarray(Image.open(fitted).convert('RGB')).astype(float)
mask = np.asarray(Image.open(mask_path).convert('L')) > 127
r, g, b = img[..., 0], img[..., 1], img[..., 2]
rows = np.arange(img.shape[0])[:, None]
# tights: dark wine red, low saturation compared with the velvet; take them well below the old hem
tights = mask & (rows > 1060) & (rows < 1250)
zone = mask & (rows >= hem) & (rows < 1060)
source = ~tights
_, (iy, ix) = ndimage.distance_transform_edt(source, return_indices=True)
filled = img.copy()
# keep the legs' shading: average colour per column band from the tights right below
filled[zone] = img[iy[zone], ix[zone]]
smooth = np.dstack([ndimage.gaussian_filter(filled[..., c], 6) for c in range(3)])
filled[zone] = smooth[zone]
filled[~mask] = 128
Image.fromarray(filled.clip(0, 255).astype(np.uint8)).save(out)
