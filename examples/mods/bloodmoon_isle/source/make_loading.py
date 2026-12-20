#!/usr/bin/env python3
"""The example's loading picture: a capture of the isle from the game itself (an engine screenshot of the mod's own
map with the HUD off, source/loading/isle_capture.jpg), cropped to 4:3, graded towards the Blood Moon's red, with a
dark vignette, a thin frame and a dark band at the bottom with a slot where the game draws its loading bar (x 519-1416,
y 1377-1419 of 1920 x 1440: the 640 x 480 reference slot times three). Own work, free to reuse like the example.

    python3 make_loading.py [--capture <png or jpg>] [--out <png>]

Writes mods/bloodmoon_isle/assets/icons_x2/bloodmoon_isle_loading.png (1920 x 1440), which tables/loading_pictures.yml
names for both of the mod's maps; tools/cook_mod.py cooks it (bloodmoon_isle_loading.oytex beside it and in the
Android overlay). The capture was taken with a screenshot tour (devdocs/agents/GAME_RUNS.md): the isle from the
north-west at dusk, `commands: ["render hud off", "time set 19:40"]`, at 1920 x 1440. Needs python3 with NumPy and
Pillow.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

WIDTH, HEIGHT = 1920, 1440
SLOT = (519, 1377, 1416, 1419)
BAND_TOP = 1344


def crop_to_4_3(image):
    width, height = image.size
    if width * 3 > height * 4:
        target = height * 4 // 3
        left = (width - target) // 2
        image = image.crop((left, 0, left + target, height))
    else:
        target = width * 3 // 4
        top = (height - target) // 2
        image = image.crop((0, top, width, top + target))
    return image.resize((WIDTH, HEIGHT), Image.LANCZOS)


def grade(pixels):
    """Shadows towards a deep crimson, highlights a little warmer; the mid-tones keep their colour."""
    luma = pixels @ np.array([0.2126, 0.7152, 0.0722])
    shadow = np.clip(1.0 - luma / 0.5, 0.0, 1.0)[..., None]
    highlight = np.clip((luma - 0.6) / 0.4, 0.0, 1.0)[..., None]
    tinted = pixels * (1.0 - 0.35 * shadow) + np.array([0.20, 0.02, 0.03]) * 0.35 * shadow
    tinted = tinted * (1.0 - 0.15 * highlight) + np.array([1.0, 0.82, 0.70]) * tinted * 0.15 * highlight
    return np.clip(tinted, 0.0, 1.0)


def vignette(pixels):
    y, x = np.mgrid[0:HEIGHT, 0:WIDTH]
    distance = np.sqrt(((x - WIDTH / 2) / (WIDTH / 2)) ** 2 + ((y - HEIGHT * 0.45) / (HEIGHT / 2)) ** 2)
    shade = 1.0 - 0.55 * np.clip(distance - 0.55, 0.0, 1.0) ** 1.5
    return pixels * shade[..., None]


def frame(pixels):
    out = pixels.copy()
    # The band: near black with a faint red, fading in over 48 rows above it.
    band = np.array([0.045, 0.02, 0.022])
    for row in range(BAND_TOP - 48, HEIGHT):
        weight = 1.0 if row >= BAND_TOP else (row - (BAND_TOP - 48)) / 48.0
        out[row] = out[row] * (1.0 - weight) + band * weight
    # A thin double frame: dull gold outside, crimson inside.
    gold, crimson = np.array([0.55, 0.42, 0.22]), np.array([0.45, 0.06, 0.07])
    for inset, colour, width in ((10, gold, 3), (18, crimson, 2)):
        out[inset:inset + width, inset:WIDTH - inset] = colour
        out[HEIGHT - inset - width:HEIGHT - inset, inset:WIDTH - inset] = colour
        out[inset:HEIGHT - inset, inset:inset + width] = colour
        out[inset:HEIGHT - inset, WIDTH - inset - width:WIDTH - inset] = colour
    # The bar's slot: a recess one shade darker, with a gold rim two pixels outside it.
    left, top, right, bottom = SLOT
    out[top - 4:bottom + 4, left - 4:right + 4] = gold * 0.8
    out[top - 2:bottom + 2, left - 2:right + 2] = np.array([0.02, 0.01, 0.01])
    return out


def main():
    source_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--capture", type=Path, default=source_dir / "loading" / "isle_capture.jpg")
    parser.add_argument("--out", type=Path,
                        default=source_dir.parent / "mods/bloodmoon_isle/assets/icons_x2/bloodmoon_isle_loading.png")
    args = parser.parse_args()
    image = crop_to_4_3(Image.open(args.capture).convert("RGB"))
    image = image.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    pixels = np.asarray(image, dtype=np.float64) / 255.0
    pixels = frame(vignette(grade(pixels)))
    result = Image.fromarray(np.round(pixels * 255.0).astype(np.uint8), "RGB")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    result.save(args.out, optimize=True)
    args.out.chmod(0o644)
    print(f"wrote {args.out} ({args.out.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    main()
