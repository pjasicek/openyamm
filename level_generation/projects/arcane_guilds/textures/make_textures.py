"""Turns the Codex edits (raw/<name>.png) into the guild textures at the three tiers.

- `box`: the original x4 master keeps every pixel outside the edit box (native pixels, art.json), so seams and
  texture families stay exact. The edit is first fitted to the original by a per-channel gain and offset measured
  outside the box (where both should agree), then blended in with a feather of FEATHER native pixels.
- `tile`: the whole edit is used; its opposite edges are pulled together by a short ramp (`seamless`), and its
  brightness is matched to the original's mean so the roof reads at the same level as the town's.

Writes <world>/x4/<name>.png (four times the native size), <world>/x2/<name>.png and <world>/x1/<name>.bmp (the
logical size, the original's), MIRRORS (the right leaf of a double door), and review/compare.png.

python3 -I make_textures.py [name ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FEATHER = 2
MIRRORS = {"arc7dorl": "arc7dorr"}


def load_original(item):
    base = ROOT / "assets_source/worlds" / item["world"]
    x4 = Image.open(base / "textures_x4" / f"{item['source']}.png").convert("RGB")
    native = base / "textures" / f"{item['source']}.bmp"
    size = Image.open(native).size if native.exists() else (x4.width // 4, x4.height // 4)
    return x4, size


def fit_outside(raw, original, mask):
    """Per-channel gain and offset from raw to original over the pixels outside the box."""
    out = raw.copy()
    keep = mask < 0.01
    for c in range(3):
        a, b = raw[..., c][keep], original[..., c][keep]
        gain, offset = np.polyfit(a, b, 1) if a.std() > 1 else (1.0, b.mean() - a.mean())
        out[..., c] = raw[..., c] * gain + offset
    return np.clip(out, 0, 255)


def box_mask(shape, box, scale):
    h, w = shape
    mask = Image.new("L", (w, h), 0)
    x0, y0, x1, y1 = (v * scale for v in box)
    f = FEATHER * scale
    ImageDraw.Draw(mask).rectangle([x0 + f, y0 + f, x1 - f - 1, y1 - f - 1], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(f / 2))
    return np.asarray(mask, dtype=np.float64) / 255.0


def smooth_along(line, radius):
    """Box-blurs an edge line (length, channels) with wrap-around, so the edge correction carries no texel noise."""
    kernel = np.ones(2 * radius + 1) / (2 * radius + 1)
    padded = np.concatenate([line[-radius:], line, line[:radius]])
    return np.stack([np.convolve(padded[:, c], kernel, mode="valid") for c in range(line.shape[1])], axis=1)


def seamless(image):
    """The Codex roof edits already repeat nearly seamlessly (their wrap difference is close to the difference
    between neighbouring texel lines), so the opposite edges are only pulled together: half the smoothed edge
    difference, faded out over RAMP texels on both sides. A half-period crossfade would ghost the tile rows."""
    out = image.copy()
    for axis in (1, 0):
        work = out if axis == 1 else out.transpose(1, 0, 2)
        n = work.shape[1]
        ramp = max(8, n // 32)
        delta = smooth_along((work[:, -1] - work[:, 0]) / 2, 6)
        fade = np.clip(1 - np.arange(n) / ramp, 0, 1)
        work += delta[:, None, :] * fade[None, :, None]
        work -= delta[:, None, :] * fade[::-1][None, :, None]
    return out


def make(item):
    original_image, native_size = load_original(item)
    original = np.asarray(original_image, dtype=np.float64)
    h, w = original.shape[:2]
    raw = np.asarray(Image.open(HERE / "raw" / f"{item['name']}.png").convert("RGB").resize((w, h), Image.LANCZOS),
                     dtype=np.float64)
    scale = w // native_size[0]
    if item["mode"] == "box":
        mask = box_mask((h, w), item["box"], scale)
        fitted = fit_outside(raw, original, mask)
        result = original * (1 - mask[..., None]) + fitted * mask[..., None]
    else:
        result = seamless(raw)
        luminance = lambda a: (a * [0.299, 0.587, 0.114]).sum(axis=2).mean()  # noqa: E731
        result = np.clip(result * luminance(original) / max(luminance(result), 1), 0, 255)
    return Image.fromarray(result.round().astype(np.uint8)), native_size


def save(world, name, image, native_size):
    for tier, size, suffix in (("x4", image.size, ".png"), ("x2", (native_size[0] * 2, native_size[1] * 2), ".png"),
                               ("x1", native_size, ".bmp")):
        folder = HERE / world / tier
        folder.mkdir(parents=True, exist_ok=True)
        out = image if size == image.size else image.resize(size, Image.LANCZOS)
        out.save(folder / f"{name}{suffix}")


def main():
    items = json.loads((HERE / "art.json").read_text())
    wanted = set(sys.argv[1:])
    tiles = []
    for item in items:
        if wanted and item["name"] not in wanted:
            continue
        if not (HERE / "raw" / f"{item['name']}.png").exists():
            print("missing raw", item["name"])
            continue
        image, native_size = make(item)
        save(item["world"], item["name"], image, native_size)
        tiles.append((item, image))
        if item["name"] in MIRRORS:
            save(item["world"], MIRRORS[item["name"]], image.transpose(Image.FLIP_LEFT_RIGHT), native_size)
        print(item["name"], image.size, native_size)
    if not tiles:
        return
    cell = 300
    sheet = Image.new("RGB", (cell * 2 + 10, len(tiles) * (cell + 20)), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    for row, (item, image) in enumerate(tiles):
        original, _ = load_original(item)
        for column, picture in enumerate((original, image)):
            picture = picture.copy()
            picture.thumbnail((cell, cell))
            sheet.paste(picture, (column * (cell + 10), row * (cell + 20)))
        draw.text((4, row * (cell + 20) + cell + 2), f"{item['source']} -> {item['name']}", fill=(255, 255, 255))
    (HERE / "review").mkdir(exist_ok=True)
    sheet.save(HERE / "review" / "compare.png")


if __name__ == "__main__":
    main()
