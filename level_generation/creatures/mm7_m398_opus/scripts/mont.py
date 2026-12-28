"""mont.py <out> <columns> <size> <pictures...>: pictures side by side"""
import sys
from PIL import Image
o, k, z, *f = sys.argv[1:]; k, z = int(k), int(z); im = [Image.open(x).convert('RGB').resize((z, z), 3) for x in f]; s = Image.new('RGB', (z * k, z * -(-len(im) // k))); [s.paste(x, (i % k * z, i // k * z)) for i, x in enumerate(im)]; s.save(o)
