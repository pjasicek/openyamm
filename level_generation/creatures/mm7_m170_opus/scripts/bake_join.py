"""bake_join.py <set> <n>: joins the shares of bake.py."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; w, n = sys.argv[1], int(sys.argv[2])
for k in ('normal', 'id'):
    A = [np.asarray(Image.open(P / f'work/{w}_{k}.{i}.png').convert('RGB')) for i in range(n)]; bg = np.array([127.5, 127.5, 255.] if k == 'normal' else [0, 0, 0.]); O = A[0].copy()
    for a in A[1:]: m = (np.abs(a - bg) > 1).any(-1); O[m] = a[m]
    Image.fromarray(O).save(P / f'work/{w}_{k}.png'); print(k, 'covered', round(float((np.abs(O - bg) > 1).any(-1).mean()), 3))
