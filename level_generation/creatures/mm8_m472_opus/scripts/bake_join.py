"""bake_join.py <set> <n>: the normal maps of the bake shards work/<set>_normal_<i>.png -> work/<set>_normal.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; w, n = sys.argv[1], int(sys.argv[2]); Image.MAX_IMAGE_PIXELS = None; N = None
for i in range(n):
    a = np.array(Image.open(P / f'work/{w}_normal_{i}.png').convert('RGB'))
    if N is None: N = a
    else: k = np.abs(a.astype(int) - [128, 128, 255]).max(2) > 1; N[k] = a[k]
Image.fromarray(N).save(P / f'work/{w}_normal.png'); print('JOINED', w)
