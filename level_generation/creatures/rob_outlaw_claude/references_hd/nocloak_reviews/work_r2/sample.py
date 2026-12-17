import sys
import numpy as np
from PIL import Image

# usage: sample.py path x0 y0 x1 y1 [...more boxes]
im = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
args = [int(a) for a in sys.argv[2:]]
for i in range(0, len(args), 4):
    x0, y0, x1, y1 = args[i:i + 4]
    reg = im[y0:y1, x0:x1]
    m = reg[..., 3] > 200
    px = reg[..., :3][m]
    if len(px) == 0:
        print((x0, y0, x1, y1), 'empty')
        continue
    mean = px.mean(axis=0)
    med = np.median(px, axis=0)
    print((x0, y0, x1, y1), 'mean', mean.round(0), 'median', med.round(0), 'n', len(px))
