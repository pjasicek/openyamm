import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA'))
    z = a[..., 3] == 0
    rgb = a[..., :3][z].astype(int)
    print('/'.join(p.split('/')[-2:]), 'rgb under a=0: mean', rgb.mean(0).round(1), 'nonzero', int((rgb.sum(1) > 0).sum()),
          'of', int(z.sum()))
