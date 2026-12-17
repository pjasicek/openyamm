"""Crop and upscale a region of an audit panel: crop.py <in> <out> x0 y0 x1 y1 [scale]."""
import sys

from PIL import Image


def main():
    src, dst = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
    scale = int(sys.argv[7]) if len(sys.argv) > 7 else 3
    img = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
    img = img.resize((img.width * scale, img.height * scale), Image.LANCZOS)
    img.save(dst)


if __name__ == '__main__':
    main()
