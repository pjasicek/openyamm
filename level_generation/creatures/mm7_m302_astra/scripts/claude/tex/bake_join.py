"""bake_join.py <set> <n>: work/<set>_normal_<i>.png and _id_<i>.png of the shards -> work/<set>_normal.png, _id.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[3]; import os; WD = P / os.environ.get('WORKDIR', 'work/tex'); w, n = sys.argv[1], int(sys.argv[2]); Image.MAX_IMAGE_PIXELS = None; N, I = None, None
for i in range(n):
    a = np.array(Image.open(WD / f'{w}_normal_{i}.png').convert('RGB'))
    if N is None: N = a; base = np.median(a.reshape(-1, 3)[::97], 0) if False else np.array([128, 128, 255]); continue
    k = np.abs(a.astype(int) - base).max(2) > 1; N[k] = a[k]
(WD / f'{w}_normal_raw.png').unlink(missing_ok=True); Image.fromarray(N).save(WD / f'{w}_normal.png'); print('JOINED', w)
