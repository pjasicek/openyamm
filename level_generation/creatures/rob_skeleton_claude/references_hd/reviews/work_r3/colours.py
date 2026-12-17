import sys
import numpy as np
from PIL import Image
# usage: colours.py img x0 y0 x1 y1 [label] ... (groups of 6)
a = sys.argv[1:]
for i in range(0, len(a), 6):
    p, x0, y0, x1, y1, lab = a[i:i + 6]
    im = np.array(Image.open(p).convert('RGBA')).astype(np.float32)
    c = im[int(y0):int(y1), int(x0):int(x1)]
    m = c[..., 3] > 200
    px = c[m][:, :3]
    med = np.median(px, axis=0).astype(int)
    print(f'{lab:28s} median #{med[0]:02x}{med[1]:02x}{med[2]:02x}  mean {px.mean(axis=0).astype(int)} n {len(px)}')
