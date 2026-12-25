"""split.py <sheet.png> <part height>: cuts a long sheet into <sheet>_p<n>.png"""
import sys; from PIL import Image
f, h = sys.argv[1], int(sys.argv[2]); i = Image.open(f)
for n, y in enumerate(range(0, i.height, h)): o = f'{f[:-4]}_p{n}.png'; i.crop((0, y, i.width, min(i.height, y + h))).save(o); print(o)
