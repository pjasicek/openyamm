"""sheet4.py <dir> <out> <px> <set ...>: the four views of several sets, one row each"""
import sys
from PIL import Image
d, o, s = sys.argv[1], sys.argv[2], int(sys.argv[3]); S = sys.argv[4:]; W = Image.new('RGB', (s * 4, s * len(S)))
for j, n in enumerate(S):
    for i, v in enumerate(('front', 'left', 'back', 'right')): W.paste(Image.open(f'{d}/{n}_{v}.png').convert('RGB').resize((s, s), Image.LANCZOS), (i * s, j * s))
W.save(o)
