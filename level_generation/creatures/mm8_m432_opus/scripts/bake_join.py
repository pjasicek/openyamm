"""bake_join.py <set> <n>: work/<set>_normal_<i>.png and _id_<i>.png of the shards -> work/<set>_normal.png, _id.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; w, n = sys.argv[1], int(sys.argv[2]); Image.MAX_IMAGE_PIXELS = None; N, I = None, None
for i in range(n):
    a = np.array(Image.open(P / f'work/{w}_normal_{i}.png').convert('RGB')); b = np.array(Image.open(P / f'work/{w}_id_{i}.png').convert('L'))
    if N is None: N, I = a, b; base = np.median(a.reshape(-1, 3)[::97], 0) if False else np.array([128, 128, 255]); continue
    k = np.abs(a.astype(int) - base).max(2) > 1; N[k] = a[k]; k = b > 0; I[k] = b[k]
Image.fromarray(N).save(P / f'work/{w}_normal.png'); Image.fromarray(I).save(P / f'work/{w}_id.png'); print('JOINED', w, float((I > 0).mean()))
(P / f'work/{w}_normal_raw.png').unlink(missing_ok=True)      # the copy clean_normal.py made of an earlier bake
