"""Put a Qwen painting on the flat grey 128 that fit_warp.py --grey expects:
python men_mm6/flat_backdrop.py <painting> <mask> <out>

Qwen's quality-only repaints (men_mm6/quality_pose.py) come on a lit gradient instead of flat grey. The gradient is
taken from the pixels well away from the pose mask (45 px: Qwen may paint an arm that far off MMerge's), blurred into a
smooth backdrop; pixels close to it in colour become grey 128, eased over a small colour range.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

painting, mask_path, out = sys.argv[1:4]
rgb = np.asarray(Image.open(painting).convert('RGB')).astype(float)
mask = np.asarray(Image.open(mask_path).convert('L')) > 127
far = ndimage.distance_transform_edt(~mask) > 45
weight = ndimage.gaussian_filter(far * 1.0, 40)
backdrop = np.dstack([ndimage.gaussian_filter(rgb[..., k] * far, 40) for k in range(3)])
backdrop /= np.maximum(weight, 1e-6)[..., None]
distance = np.abs(rgb - backdrop).max(axis=2)
figure = np.clip((distance - 10) / 16, 0, 1)[..., None]
flat = rgb * figure + 128 * (1 - figure)
Image.fromarray(flat.round().clip(0, 255).astype(np.uint8)).save(out)
print('flat backdrop', out, 'figure', int((figure[..., 0] > 0.5).sum()), 'px')
