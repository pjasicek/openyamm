"""Alpha histogram summary and comparison to a base master. Usage: alpha.py <img> [<base>]"""
import sys
from PIL import Image, ImageChops

a = Image.open(sys.argv[1]).convert("RGBA").getchannel("A")
h = a.histogram()
top = sorted(range(256), key=lambda i: -h[i])[:5]
print(sys.argv[1].split("/")[-1], "top alpha values", [(i, h[i]) for i in top], "mid(16-239)", sum(h[16:240]))
if len(sys.argv) > 2:
    b = Image.open(sys.argv[2]).convert("RGBA").getchannel("A")
    hb = b.histogram()
    topb = sorted(range(256), key=lambda i: -hb[i])[:5]
    print("  base top", [(i, hb[i]) for i in topb])
    d = ImageChops.difference(a, b)
    dh = d.histogram()
    print("  alpha diff >32 px", sum(dh[33:]), "max diff", max(i for i in range(256) if dh[i]))
