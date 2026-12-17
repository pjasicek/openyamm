import sys
import numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGBA'))
b = np.array(Image.open(sys.argv[2]).convert('RGBA'))
al, bl = a[..., 3].astype(int), b[..., 3].astype(int)
print('alpha identical:', (al == bl).all(), 'max diff', np.abs(al - bl).max())
h = np.histogram(al, bins=[0, 1, 8, 32, 128, 224, 255, 256])[0]
print('hist 0|1-7|8-31|32-127|128-223|224-254|255:', (h / al.size * 100).round(2))
# where low alpha lives: rgb of low alpha pixels
low = (al > 0) & (al < 8)
if low.any():
    print('low alpha mean rgb', a[low][:, :3].mean(axis=0).round(1))
