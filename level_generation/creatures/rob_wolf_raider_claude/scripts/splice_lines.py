"""Replace lines first..last (1-based, inclusive) of a file with the contents of another file.
Usage: python3 splice_lines.py <file> <first> <last> <block file>"""
import sys

path, first, last, block = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
lines = open(path).read().split('\n')
new = open(block).read().rstrip('\n').split('\n')
out = lines[:first - 1] + new + lines[last:]
open(path, 'w').write('\n'.join(out))
print(f'{path}: lines {first}-{last} ({last - first + 1}) -> {len(new)} lines')
