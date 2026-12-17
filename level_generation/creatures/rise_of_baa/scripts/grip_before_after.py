#!/usr/bin/env python3
"""Put a grip check's before and after sheets side by side (before left, after right) into one PNG.

Usage: grip_before_after.py <before sheet png> <after sheet png> <out png>"""
import sys

from PIL import Image

a, b = Image.open(sys.argv[1]).convert('RGB'), Image.open(sys.argv[2]).convert('RGB')
out = Image.new('RGB', (a.width + b.width + 12, max(a.height, b.height)), (20, 20, 24))
out.paste(a, (0, 0))
out.paste(b, (a.width + 12, 0))
out.save(sys.argv[3])
print('WROTE', sys.argv[3], out.size)
