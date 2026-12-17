import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA'))[..., 3]
    hist = np.histogram(a, bins=[0, 1, 64, 128, 192, 255, 256])[0]
    ys, xs = np.nonzero(a > 0)
    edges = (a[0, :].max(), a[-1, :].max(), a[:, 0].max(), a[:, -1].max())
    print(p.split('creatures/')[-1], 'hist[0|1-63|64-127|128-191|192-254|255]=', list(hist), 'edge max t/b/l/r=', edges)
