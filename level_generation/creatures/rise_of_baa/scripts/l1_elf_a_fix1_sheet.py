"""Lane L1, 2026-12-11 (item 22, elf tier A fix 1): before / after / base sheets for reviews/fix1/.

    before_after_full.png     the five views: before | after | base (on grey)
    before_after_detail.png   the fixed places at full size: before | after | base
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

A = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/"
         "masters/a")
BEFORE, AFTER, BASE, OUT = A / "head/raw/before_fix1", A / "head", A / "base", A / "reviews/fix1"
GREY = (128, 128, 128)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
except OSError:
    FONT = ImageFont.load_default()


def on_grey(p, box=None, scale=1.0):
    im = Image.open(p).convert("RGBA")
    if box:
        im = im.crop(box)
    bg = Image.new("RGBA", im.size, GREY + (255,))
    bg.alpha_composite(im)
    out = bg.convert("RGB")
    if scale != 1.0:
        out = out.resize((round(out.width * scale), round(out.height * scale)), Image.LANCZOS)
    return out


def sheet(rows, path, title):
    """rows: [(label, [images])]"""
    pad, head = 8, 34
    w = max(sum(i.width for i in ims) + pad * (len(ims) + 1) for _, ims in rows)
    h = head + sum(ims[0].height + head + pad for _, ims in rows)
    out = Image.new("RGB", (w, h), (60, 60, 60))
    d = ImageDraw.Draw(out)
    d.text((pad, 6), title, fill=(255, 255, 255), font=FONT)
    y = head
    for label, ims in rows:
        d.text((pad, y + 6), label, fill=(255, 230, 120), font=FONT)
        y += head
        x = pad
        for im in ims:
            out.paste(im, (x, y))
            x += im.width + pad
        y += ims[0].height + pad
    out.save(path)
    print(f"wrote {path} {out.size}")


def main():
    views = ["01_front", "02_back", "03_left", "04_right", "00_three_quarter"]
    rows = [(f"{v}: before | after | base", [on_grey(d / f"{v}.png", (60, 80, 1194, 1200), 0.42)
                                              for d in (BEFORE, AFTER, BASE)]) for v in views]
    sheet(rows, OUT / "before_after_full.png", "Corrupted Elf tier A head, fix 1: before | after | base")
    details = [
        ("01 face (landmark warp) and brows", "01_front", (440, 400, 910, 960), 0.8),
        ("01 his left ear (image right): rim out to the base, braid end above the tip", "01_front",
         (880, 320, 1040, 660), 1.0),
        ("01 his right ear (image left): rim out to the base", "01_front", (330, 320, 490, 660), 1.0),
        ("01 lock tip at the collar (image left)", "01_front", (330, 960, 470, 1110), 1.2),
        ("02 ears lowered to the side views' height, side bands repainted", "02_back", (220, 300, 940, 880), 0.6),
        ("03 profile, jaw underside, lock over the collar", "03_left", (90, 420, 520, 1110), 0.6),
        ("04 profile, nose, mouth, jaw underside; ear tip", "04_right", (560, 330, 1160, 1000), 0.55),
        ("00 brows (the 21 stray alpha specks are removed)", "00_three_quarter", (200, 420, 640, 640), 0.9),
    ]
    rows = [(label, [on_grey(d / f"{v}.png", box, s) for d in (BEFORE, AFTER, BASE)])
            for label, v, box, s in details]
    sheet(rows, OUT / "before_after_detail.png", "Fix 1 details: before | after | base")


if __name__ == "__main__":
    main()
