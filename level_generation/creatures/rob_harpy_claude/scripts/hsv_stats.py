"""HSV percentiles (5/25/50/75/95) of an image inside boxes, to set add_region classify boxes. Read only.

    hsv_stats.py <image.png> <name>=x0,y0,x1,y1 ..."""
import sys

import numpy as np
from PIL import Image

img = Image.open(sys.argv[1]).convert('RGB')
hsv = np.asarray(img.convert('HSV'), np.float64) / 255
for arg in sys.argv[2:]:
    name, box = arg.split('=')
    x0, y0, x1, y1 = (int(v) for v in box.split(','))
    part = hsv[y0:y1, x0:x1].reshape(-1, 3)
    q = np.percentile(part, [5, 25, 50, 75, 95], axis=0)
    print(f'{name}: hue {np.round(q[:, 0] * 360).astype(int).tolist()} sat {np.round(q[:, 1], 2).tolist()} '
          f'val {np.round(q[:, 2], 2).tolist()}')
