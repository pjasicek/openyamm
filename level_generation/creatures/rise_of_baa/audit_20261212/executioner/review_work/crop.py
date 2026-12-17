"""Crop and upscale a region of an image: crop.py <src> <x0> <y0> <x1> <y1> <scale> <out>."""
import sys

from PIL import Image


def main():
    src, x0, y0, x1, y1, scale, out = sys.argv[1:8]
    img = Image.open(src).convert("RGB")
    box = (int(x0), int(y0), int(x1), int(y1))
    part = img.crop(box)
    s = float(scale)
    part = part.resize((int(part.width * s), int(part.height * s)), Image.LANCZOS)
    part.save(out)


if __name__ == "__main__":
    main()
