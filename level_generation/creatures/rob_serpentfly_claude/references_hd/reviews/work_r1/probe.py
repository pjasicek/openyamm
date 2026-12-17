import sys
import numpy as np
from PIL import Image

# probe.py x y img...
x, y = int(sys.argv[1]), int(sys.argv[2])
for p in sys.argv[3:]:
    im = np.array(Image.open(p).convert('RGBA'))
    print(p.split('creatures/')[-1], [tuple(im[y, xx]) for xx in range(x - 6, x + 7, 3)])
