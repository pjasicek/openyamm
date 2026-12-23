"""Carve a smooth concave corner into a layer's left outline (alpha only, inward only).

Between rows y0 and y1 the outline is moved to x(y) = x0 - (x0 - x1) * t**power, t = (y - y0) / (y1 - y0);
everything left of it loses its alpha (antialiased one pixel wide). Used where the mask fit leaves a
semi-transparent ledge, as girlb's strap top beside the neck.
"""
import argparse

from PIL import Image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer')
    parser.add_argument('out')
    parser.add_argument('--start', required=True, help='x0,y0: point on the neck edge')
    parser.add_argument('--end', required=True, help='x1,y1: point on the shoulder edge')
    parser.add_argument('--power', type=float, default=1.5)
    args = parser.parse_args()
    x0, y0 = (float(v) for v in args.start.split(','))
    x1, y1 = (float(v) for v in args.end.split(','))
    image = Image.open(args.layer).convert('RGBA')
    pixels = image.load()
    for y in range(int(y0), int(y1) + 1):
        t = (y + 0.5 - y0) / (y1 - y0)
        t = min(max(t, 0.0), 1.0)
        edge = x0 - (x0 - x1) * t ** args.power
        for x in range(0, int(edge) + 2):
            coverage = min(max(x + 0.5 - edge + 0.5, 0.0), 1.0)
            r, g, b, a = pixels[x, y]
            limit = int(round(255 * coverage))
            if a > limit:
                pixels[x, y] = (r, g, b, limit)
    image.save(args.out)


if __name__ == '__main__':
    main()
