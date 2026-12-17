"""Mark low-alpha haze / stray pixels away from the body in magenta on grey, for one master."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
a = np.array(im)[..., 3]
body = a > 128
dist = ndimage.distance_transform_edt(~body)
fringe = (a > 0) & (dist > 4)
bg = Image.new('RGBA', im.size, (60, 60, 70, 255))
bg.alpha_composite(im)
out = np.array(bg.convert('RGB'))
out[fringe] = (255, 0, 255)
ys, xs = np.nonzero(fringe)
if len(ys):
    print('fringe px', len(ys), 'x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), 'max a', int(a[fringe].max()))
Image.fromarray(out).resize((im.width // 2, im.height // 2)).save(dst)
