#!/usr/bin/env python3
"""Vela's Hut's still picture: the house screen's picture when it has no video (tables/houses.yml `picture`).

A capture of the hut from the game itself (the listing's mods/bloodmoon_isle/listing/hut.png, an engine screenshot of
the isle with the HUD off), cropped round the hut to the shape of the house screen's video area (460 x 344 at the
design size), at twice that size, with the Blood Moon's red deepened in the shadows and a dark vignette. Own work,
free to reuse like the example. A mod of your own would paint the room inside instead: any picture of that shape.

    python3 make_hut_picture.py [--capture <png or jpg>] [--out <png>]

Writes mods/bloodmoon_isle/assets/icons_x2/bloodmoon_isle_vela_hut.png (920 x 688), which the game draws as it is.
Needs python3 with NumPy and Pillow.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 920, 688
# The hut's middle in the capture (1600 x 900): the crop keeps it a little right of the middle, the trees on the left.
CENTRE_X = 900


def crop_to_area(image):
    width, height = image.size
    target = height * WIDTH // HEIGHT
    left = max(0, min(width - target, CENTRE_X - target // 2))
    return image.crop((left, 0, left + target, height)).resize((WIDTH, HEIGHT), Image.LANCZOS)


def grade(pixels):
    """Shadows towards a deep crimson, then a vignette that darkens the corners."""
    luma = pixels @ np.array([0.299, 0.587, 0.114])
    shadow = np.clip(1.0 - luma / 0.55, 0.0, 1.0)[..., None]
    crimson = np.array([0.32, 0.06, 0.07])
    pixels = pixels * (1.0 - 0.35 * shadow) + crimson * 0.35 * shadow
    ys, xs = np.mgrid[0:HEIGHT, 0:WIDTH]
    distance = np.hypot((xs - WIDTH / 2) / (WIDTH / 2), (ys - HEIGHT / 2) / (HEIGHT / 2))
    vignette = np.clip(1.0 - 0.45 * np.clip(distance - 0.55, 0.0, 1.0) ** 1.5, 0.0, 1.0)[..., None]
    return np.clip(pixels * vignette, 0.0, 1.0)


def main():
    here = Path(__file__).resolve().parent
    mod = here.parent / "mods" / "bloodmoon_isle"
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--capture", type=Path, default=mod / "listing" / "hut.png")
    parser.add_argument("--out", type=Path, default=mod / "assets" / "icons_x2" / "bloodmoon_isle_vela_hut.png")
    arguments = parser.parse_args()

    image = crop_to_area(Image.open(arguments.capture).convert("RGB"))
    pixels = grade(np.asarray(image, dtype=np.float64) / 255.0)
    Image.fromarray((pixels * 255.0 + 0.5).astype(np.uint8), "RGB").save(arguments.out, optimize=True)
    print(f"wrote {arguments.out}")


if __name__ == "__main__":
    main()
