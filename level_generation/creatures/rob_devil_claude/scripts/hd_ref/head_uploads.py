"""Head retexture inputs from L1's head turnaround: front, left (the right profile mirrored: the head is symmetric),
back, right (the profile faces image right: its right side). Fully transparent pixels get RGB 0.
Args: <head masters dir> <out dir>"""
import os, sys
import numpy as np
from PIL import Image, ImageOps
SRC, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)


def clean(im):
    a = np.array(im.convert('RGBA'))
    a[a[..., 3] == 0, :3] = 0
    return Image.fromarray(a, 'RGBA')


front = clean(Image.open(os.path.join(SRC, '00_front.png')))
prof = clean(Image.open(os.path.join(SRC, '02_profile.png')))
back = clean(Image.open(os.path.join(SRC, '03_back.png')))
front.save(os.path.join(OUT, 'head_front.png'))
ImageOps.mirror(prof).save(os.path.join(OUT, 'head_left.png'))
back.save(os.path.join(OUT, 'head_back.png'))
prof.save(os.path.join(OUT, 'head_right.png'))
for n in ('front', 'left', 'back', 'right'):
    im = Image.open(os.path.join(OUT, f'head_{n}.png'))
    a = np.array(im)
    print('HEADUP', n, im.size, im.mode, 'clear', round(float((a[..., 3] == 0).mean()), 3))
