#!/usr/bin/env python3
"""The Mods page's likes glyph, a thumbs-up (the mockup's `.g-like` in ../mods.css), as a 48x48 white shape the game
tints with drawTextureColor, like the other omenu glyphs (party_creation_study_20261101/native/make_glyphs.py). Drawn
at 8x and downsampled for clean edges.

    python3 level_generation/ui/mods_page_20261220/native/make_like_glyph.py
"""
import os

from PIL import Image, ImageDraw

SIZE = 48
SUPER = 8
SCALE = 2.0  # the mockup's 24-unit view box onto 48 pixels
OUT = os.path.join(os.path.dirname(__file__), "../../../../assets_dev/engine/hud_x2/menus")


def cubic(start, c1, c2, end, steps=16):
    points = []
    for i in range(1, steps + 1):
        t = i / steps
        u = 1 - t
        points.append((u ** 3 * start[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * end[0],
                       u ** 3 * start[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * end[1]))
    return points


def main():
    # M8 21V10l5-8c1.7 0 2.6 1.2 2.2 2.8L14.4 8H20c1.2 0 2.1 1.1 1.9 2.3l-1.5 8.6c-.2 1.2-1.2 2.1-2.4 2.1z
    hand = [(8, 21), (8, 10), (13, 2)]
    hand += cubic((13, 2), (14.7, 2), (15.6, 3.2), (15.2, 4.8))
    hand += [(14.4, 8), (20, 8)]
    hand += cubic((20, 8), (21.2, 8), (22.1, 9.1), (21.9, 10.3))
    hand += [(20.4, 18.9)]
    hand += cubic((20.4, 18.9), (20.2, 20.1), (19.2, 21), (18, 21))
    image = Image.new("L", (SIZE * SUPER, SIZE * SUPER), 0)
    draw = ImageDraw.Draw(image)
    to_pixels = lambda point: (point[0] * SCALE * SUPER, point[1] * SCALE * SUPER)
    draw.polygon([to_pixels(point) for point in hand], fill=255)
    # M2 10h4v11H2z: the cuff
    draw.rectangle([to_pixels((2, 10)), to_pixels((6, 21))], fill=255)
    # Centred vertically: the shape spans y 2..21 of 24.
    image = image.transform(image.size, Image.AFFINE, (1, 0, 0, 0, 1, -0.5 * SCALE * SUPER))
    alpha = image.resize((SIZE, SIZE), Image.LANCZOS)
    rgba = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
    rgba.putalpha(alpha)
    path = os.path.join(OUT, "omenu_glyph_like.png")
    rgba.save(path)
    os.chmod(path, 0o644)
    print(os.path.normpath(path))


if __name__ == "__main__":
    main()
