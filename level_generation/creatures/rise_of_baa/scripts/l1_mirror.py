#!/usr/bin/env python3
"""Lane L1: write <dst> as <src> mirrored left-right (the source of the replaced dst kept in raw/premirror/).

    l1_mirror.py <src.png> <dst.png>
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageOps

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
keep = dst.parent / "raw/premirror" / dst.name
keep.parent.mkdir(parents=True, exist_ok=True)
if dst.exists() and not keep.exists():
    Image.open(dst).save(keep)
tmp = dst.with_suffix(".tmp.png")
ImageOps.mirror(Image.open(src).convert("RGBA")).save(tmp)
os.replace(tmp, dst)
print(f"{dst.name} = {src.name} mirrored")
