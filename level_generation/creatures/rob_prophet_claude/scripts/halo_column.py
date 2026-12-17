#!/usr/bin/env python3
"""rob_prophet: print the front master's colours down the middle column (x given) to find the hair top inside the
halo. Usage: halo_column.py [x 510] [y0 140] [y1 360]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
x = int(sys.argv[1]) if len(sys.argv) > 1 else 510
y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 140
y1 = int(sys.argv[3]) if len(sys.argv) > 3 else 360
m = np.asarray(Image.open(HERE / 'requests' / 'masters_a' / '01_front.png').convert('RGB')).astype(int)
for y in range(y0, y1, 6):
    c = m[y, x - 2:x + 3].mean(0).round().astype(int)
    print(y, c.tolist())
