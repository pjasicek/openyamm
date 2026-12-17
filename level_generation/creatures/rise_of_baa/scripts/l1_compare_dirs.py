"""Compare same-named RGBA views in two folders: alpha IoU (alpha >= 128) and mean RGB difference inside both.

Usage: l1_compare_dirs.py <dir a> <dir b> <view.png>...
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def main():
    a_dir, b_dir = Path(sys.argv[1]), Path(sys.argv[2])
    for view in sys.argv[3:]:
        a = np.asarray(Image.open(a_dir / view).convert("RGBA")).astype(np.int32)
        b = np.asarray(Image.open(b_dir / view).convert("RGBA")).astype(np.int32)
        if a.shape != b.shape:
            print(f"{view}: size {a.shape} vs {b.shape}")
            continue
        ma, mb = a[..., 3] >= 128, b[..., 3] >= 128
        iou = (ma & mb).sum() / max(1, (ma | mb).sum())
        both = ma & mb
        diff = np.abs(a[..., :3] - b[..., :3])[both].mean() if both.any() else 0.0
        print(f"{view}: alpha IoU {iou:.4f}, opaque {int(ma.sum())} vs {int(mb.sum())}, mean RGB diff {diff:.2f}")


if __name__ == "__main__":
    main()
