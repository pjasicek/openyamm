"""Builds the Fury page's solo pictures: Terrify (in Cleave's slot) and Whirlwind (in Frenzy's slot), shown instead of
Cleave and Frenzy in a MAW solo run; Second Wind and the page itself (sbfu000, which bakes only the medallion and
its banner, nothing slot-specific) stay.

Each picture is toned as build_page.py tones the party pictures (its sepia_state on the originals' sepia ramp, only
the caption's green rune kept), fitted into the slot's box and centred on a transparent canvas of exactly the slot
picture's pixel size, so it drops into the existing rect.

Inputs: masters/fury_terrify.png, masters/fury_whirlwind.png, masters/fury_caption_3/4.png (replacement captions, see
CAPTIONS), runtime_x2/sbfu000.png and sbfu01-03a/b (built by build_page.py), mockup/fury.json (slot centres).
Outputs:
- masters/: fury_terrify_captioned.png, fury_whirlwind_captioned.png (the lit pictures with their new captions)
- runtime_x2/: sbfu04a/b (Terrify), sbfu05a/b (Whirlwind)
- previews/: fury_solo_page_normal.png, fury_solo_page_highlighted.png (full size), fury_solo_page.png (party page
  and solo page side by side, normal above, lit below, half size)

python3 -I build_solo.py
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

STUDY = Path(__file__).resolve().parents[1]
MASTERS = STUDY / "masters"
RUNTIME = STUDY / "runtime_x2"
MOCKUP = STUDY / "mockup"
PREVIEWS = STUDY / "previews"

# (master stem, slot number of the party picture it replaces, its own runtime number)
SOLO = [("fury_terrify", 1, 4), ("fury_whirlwind", 3, 5)]

# Caption swap. The paintings passed but their captions did not (Terrify's large green mark looked like a CJK
# character, Whirlwind's like a question mark, one small glyph like a 2), so each caption is erased in `box` (master
# pixels; only saturated ink, the grey haze stays) and replaced by one from masters/fury_caption_N.png
# (CODEX_BRIEF_CAPTIONS.md), minus the strokes that still read as a real mark (`drop`: component numbers of
# scipy.ndimage.label(alpha > 60), whose count `components` must match), placed at `at` (top left) `height` px tall.
CAPTIONS = {
    # caption 4 without the bar that made its large mark an X (7) and the ">" and "^" chevrons (12, 18).
    # (Caption 1 without its question mark still read as the CJK mark; caption 2 is one.)
    "fury_terrify": {"box": (505, 28, 722, 160), "caption": "fury_caption_4.png", "components": 21,
                     "drop": (7, 12, 18), "at": (514, 34), "height": 118},
    # caption 3 without the dot under its large mark (25: bowl and dot read as an Arabic letter) and its two 7-like
    # small strokes (3, 12)
    "fury_whirlwind": {"box": (458, 508, 708, 628), "caption": "fury_caption_3.png", "components": 25,
                       "drop": (3, 12, 25), "at": (466, 514), "height": 106},
}


def caption_image(spec):
    """The replacement caption: the dropped strokes cleared (with their soft edge), trimmed, scaled to height."""
    caption = Image.open(MASTERS / spec["caption"]).convert("RGBA")
    pixels = np.asarray(caption).copy()
    labels, count = ndimage.label(pixels[..., 3] > 60)
    if count != spec["components"]:
        raise SystemExit(f"{spec['caption']}: {count} strokes, expected {spec['components']}")
    dropped = ndimage.binary_dilation(np.isin(labels, spec["drop"]), iterations=3)
    pixels[dropped, 3] = 0
    caption = Image.fromarray(pixels)
    caption = caption.crop(caption.getbbox())
    width = round(caption.width * spec["height"] / caption.height)
    return caption.resize((width, spec["height"]), Image.LANCZOS)


def recaptioned(stem, image):
    spec = CAPTIONS.get(stem)
    if spec is None:
        return image
    pixels = np.asarray(image).copy()
    left, top, right, bottom = spec["box"]
    region = pixels[top:bottom, left:right].astype(np.int32)
    saturation = region[..., :3].max(axis=2) - region[..., :3].min(axis=2)
    ink = ndimage.binary_dilation((saturation > 30) & (region[..., 3] > 0), iterations=3)
    clear = ink & ((saturation > 14) | (region[..., 3] < 200))
    pixels[top:bottom, left:right][clear, 3] = 0
    result = Image.fromarray(pixels)
    caption = caption_image(spec)
    if spec["at"][0] + caption.width > result.width - 8:
        raise SystemExit(f"{stem}: the caption runs off the picture")
    result.alpha_composite(caption, spec["at"])
    return result


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def slot_picture(image, size):
    """The picture fitted into the slot's box and centred on a transparent canvas of exactly that size."""
    fitted = page_builder.maw.fit(image, size[0], size[1])
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(fitted, ((size[0] - fitted.width) // 2, (size[1] - fitted.height) // 2))
    return canvas


def compose(page, slots, state):
    canvas = page.copy()
    for slot in slots:
        image = Image.open(RUNTIME / f"sbfu{slot['number']:02d}{state}.png").convert("RGBA")
        canvas.alpha_composite(image, (int(slot["x"] * 2 - image.width / 2), int(slot["y"] * 2 - image.height / 2)))
    tab = MOCKUP / "tab_fury_u_l.png"
    if tab.exists():
        canvas.alpha_composite(Image.open(tab).convert("RGBA"), (0, 4))
    return canvas


def main():
    ramp = page_builder.maw.original_sepia_ramp()
    for stem, slot, number in SOLO:
        size = Image.open(RUNTIME / f"sbfu{slot:02d}b.png").size
        highlighted = recaptioned(stem, Image.open(MASTERS / f"{stem}.png").convert("RGBA"))
        highlighted.save(MASTERS / f"{stem}_captioned.png")
        normal = page_builder.sepia_state(highlighted, ramp)
        slot_picture(highlighted, size).save(RUNTIME / f"sbfu{number:02d}a.png")
        slot_picture(normal, size).save(RUNTIME / f"sbfu{number:02d}b.png")
        print(f"sbfu{number:02d}a/b {size[0]}x{size[1]} (slot of sbfu{slot:02d})")

    page = Image.open(RUNTIME / "sbfu000.png").convert("RGBA")
    party = json.loads((MOCKUP / "fury.json").read_text())["spells"]
    party_slots = [{"number": spell["id"], "x": spell["x"], "y": spell["y"]} for spell in party]
    replaced = {slot: number for _, slot, number in SOLO}
    solo_slots = [dict(spell, number=replaced.get(spell["number"], spell["number"])) for spell in party_slots]

    half = (page.width // 2, page.height // 2)
    label_h = 28
    sheet = Image.new("RGB", (half[0] * 2 + 30, (half[1] + label_h) * 2 + 30), (40, 36, 32))
    draw = ImageDraw.Draw(sheet)
    for row, (state, label) in enumerate((("b", "normal"), ("a", "highlighted"))):
        solo = compose(page, solo_slots, state)
        solo.convert("RGB").save(PREVIEWS / f"fury_solo_page_{label}.png")
        for column, (image, title) in enumerate(((compose(page, party_slots, state), "party (Cleave, Frenzy)"),
                                                 (solo, "MAW solo (Terrify, Whirlwind)"))):
            x = 10 + column * (half[0] + 10)
            y = 10 + row * (half[1] + label_h + 10)
            draw.text((x + 4, y + 6), f"{title}: {label}", fill=(235, 225, 205))
            sheet.paste(image.resize(half, Image.LANCZOS).convert("RGB"), (x, y + label_h))
    sheet.save(PREVIEWS / "fury_solo_page.png")
    print(PREVIEWS / "fury_solo_page.png")


page_builder = load("fury_build_page", Path(__file__).resolve().parent / "build_page.py")

if __name__ == "__main__":
    main()
