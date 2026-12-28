"""look.py <out> <mesh npz with v,f or Mesh> <at x,y,z> <size> <res> <az,el> ... [grid=cm]: clay views with a grid in centimetres for placing strokes"""
from geo import *
from PIL import Image, ImageDraw
import sys
def cells(v, f, col, at, size, res, vs, grid=0, cull=False):
    o = []
    for az, el in vs:
        im = view(v, f, col, az, el, at, size, res, cull=cull)
        if grid:
            im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA'); a = math.radians(az); r = np.array([math.cos(a), math.sin(a), 0]); h0 = np.array(at) @ r; k = res / size; g = grid / 100
            for q in np.arange(math.ceil((h0 - size / 2) / g), (h0 + size / 2) / g): x = res / 2 + (q * g - h0) * k; d.line([(x, 0), (x, res)], fill=(255, 255, 0, 60)); d.text((x + 1, 1), f'{q*grid:g}', fill=(255, 255, 0))
            for q in np.arange(math.ceil((at[2] - size / 2) / g), (at[2] + size / 2) / g): y = res / 2 - (q * g - at[2]) * k; d.line([(0, y), (res, y)], fill=(0, 255, 255, 60)); d.text((1, y), f'{q*grid:g}', fill=(0, 255, 255))
            im = np.asarray(im) / 255.
        o.append(im)
    return o
if __name__ == '__main__':
    d = np.load(sys.argv[2]); at = [float(x) for x in sys.argv[3].split(',')]; g = 0; vs = []
    for a in sys.argv[6:]:
        if a.startswith('grid='): g = float(a[5:])
        else: vs.append(tuple(float(x) for x in a.split(',')))
    c = cells(d['v'], d['f'], (.5, .56, .46), at, float(sys.argv[4]), int(sys.argv[5]), vs, g); sheet(c, min(4, len(c)), sys.argv[1])
