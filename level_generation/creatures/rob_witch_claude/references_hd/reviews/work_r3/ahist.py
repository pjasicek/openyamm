import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA'))[:, :, 3]
    vals, counts = np.unique(a, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:6]
    mid = np.count_nonzero((a > 16) & (a < 240))
    inner = np.count_nonzero(a >= 240)
    print(f"{p.split('creatures/')[-1]}: max={a.max()} top={[(int(v), int(c)) for c, v in top]} mid16-240={mid} >=240={inner}")
