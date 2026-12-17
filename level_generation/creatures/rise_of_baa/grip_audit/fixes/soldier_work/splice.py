#!/usr/bin/env python3
"""Replace lines [first, last] (1-based, inclusive) of a file with the text of another file.
Usage: splice.py <file> <first> <last> <replacement file>"""
import sys
from pathlib import Path

f, a, b, r = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
lines = f.read_text().splitlines(keepends=True)
f.write_text(''.join(lines[:a - 1]) + r.read_text() + ''.join(lines[b:]))
print(f'replaced {b - a + 1} lines of {f.name} with {len(r.read_text().splitlines())}')
