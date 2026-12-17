"""Scale selected Codex returns to the input renders' size (premultiplied Lanczos), keeping the returns as they came
in <dir>/raw/codex_native/<view>.png. Views already at the size are left alone.

    l1_scale_to.py <dir> <size> <view.png>...
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

d, size = Path(sys.argv[1]), int(sys.argv[2])
keep = d / "raw/codex_native"
for v in sys.argv[3:]:
    p = d / v
    im = Image.open(p).convert("RGBA")
    if im.size == (size, size):
        print(f"{v}: already {size}")
        continue
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / v).exists():
        shutil.copy2(p, keep / v)
    a = np.asarray(Image.open(keep / v).convert("RGBA")).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0
    big = np.stack([np.asarray(Image.fromarray(a[..., c]).resize((size, size), Image.LANCZOS)) for c in range(4)], -1)
    big = np.clip(big, 0, 255)
    al = big[..., 3:4]
    big[..., :3] = np.where(al > 0.5, big[..., :3] * 255.0 / np.maximum(al, 1e-3), 0)
    out = np.round(np.clip(big, 0, 255)).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    Image.fromarray(out).save(p)
    print(f"{v}: {im.size[0]} -> {size}")
