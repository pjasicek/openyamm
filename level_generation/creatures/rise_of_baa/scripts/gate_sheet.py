#!/usr/bin/env python3
"""Lane L1 gate sheet for a master set (copied into each rob_* project as scripts/gate_sheet.py).

Row 1: Maestro's standing_views.png scaled to the masters' row height.
Row 2: the five selected masters in Maestro's front-to-back order (01 front, 00 three-quarter, 04 right side = native
view 2, 03 left side, 02 back).
Row 3 (optional): the base's masters in the same order (R and V kinds), same scale.

Also prints an alpha/canvas/cropping check per master.

    python3 gate_sheet.py --masters <dir> --native <standing_views.png> [--base <dir> [--fit]] [--out <png>]
        [--scale 0.5]

Row 4 (--fit, R kinds): outline_fit.py overlay per view (grey both, red base only, blue master only) with the
alpha IoU against the base master (gate >= 0.95) and the largest outward/inward deviation per height band.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCRIPTS = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts")
ORDER = ["01_front.png", "00_three_quarter.png", "04_right.png", "03_left.png", "02_back.png"]
BG = (150, 150, 150, 255)
LABEL_H = 44


def font(size):
    for name in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def check(path: Path):
    im = Image.open(path)
    rgba = im.convert("RGBA")
    a = rgba.getchannel("A")
    hist = a.histogram()
    total = rgba.width * rgba.height
    clear = hist[0] / total
    solid = sum(hist[250:]) / total
    corners = [a.getpixel(p) for p in ((0, 0), (rgba.width - 1, 0), (0, rgba.height - 1),
                                        (rgba.width - 1, rgba.height - 1))]
    bbox = a.point(lambda v: 255 if v > 16 else 0).getbbox()
    margins = None
    if bbox:
        margins = (bbox[0], bbox[1], rgba.width - bbox[2], rgba.height - bbox[3])
    cropped = margins is not None and min(margins) <= 2
    print(f"  {path.name}: {im.size} {im.mode} clear {clear:.2f} solid {solid:.2f} corners {corners} "
          f"margins(l,t,r,b) {margins}{'  CROPPED?' if cropped else ''}")
    return rgba


def label(draw, xy, text):
    draw.text(xy, text, fill=(0, 0, 0, 255), font=font(30))


def row_of(images, names, cell_w, cell_h):
    row = Image.new("RGBA", (cell_w * len(images), cell_h + LABEL_H), BG)
    draw = ImageDraw.Draw(row)
    for i, (im, name) in enumerate(zip(images, names)):
        if im is not None:
            s = min(cell_w / im.width, cell_h / im.height)
            r = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
            row.alpha_composite(r, (i * cell_w + (cell_w - r.width) // 2, LABEL_H + (cell_h - r.height)))
        label(draw, (i * cell_w + 8, 6), name)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters", required=True)
    ap.add_argument("--native", required=True)
    ap.add_argument("--base")
    ap.add_argument("--out")
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--title", default="")
    ap.add_argument("--fit", action="store_true", help="R gate: outline fit row against --base")
    args = ap.parse_args()

    mdir = Path(args.masters)
    print(f"masters {mdir}")
    masters = [check(mdir / n) if (mdir / n).exists() else None for n in ORDER]
    sizes = [m.size for m in masters if m is not None]
    canvas = sizes[0] if sizes else (1024, 1536)
    cell_w, cell_h = round(canvas[0] * args.scale), round(canvas[1] * args.scale)

    rows = []
    native = Image.open(args.native).convert("RGBA")
    s = cell_h / native.height
    native = native.resize((round(native.width * s), cell_h), Image.LANCZOS)
    width = max(cell_w * 5, native.width)
    r1 = Image.new("RGBA", (width, cell_h + LABEL_H), BG)
    r1.alpha_composite(native, (0, LABEL_H))
    label(ImageDraw.Draw(r1), (8, 6), f"1 Maestro {Path(args.native).parent.name} views 0-4 (front, 3/4, right "
                                      f"side, 3/4 back, back) {args.title}")
    rows.append(r1)
    rows.append(row_of(masters, ["2 " + n[:-4] for n in ORDER], cell_w, cell_h))
    if args.base:
        bdir = Path(args.base)
        print(f"base {bdir}")
        base = [check(bdir / n) if (bdir / n).exists() else None for n in ORDER]
        rows.append(row_of(base, ["3 base " + n[:-4] for n in ORDER], cell_w, cell_h))
        if args.fit:
            # R gate: outline fit against the base masters (IoU >= 0.95 per view, outward deviation per band).
            sys.path.insert(0, str(SCRIPTS))
            import outline_fit
            fits = {r["view"]: r for r in outline_fit.run(mdir, bdir)}
            tiles = [outline_fit.overlay(mdir / n, bdir / n).convert("RGBA") if n in fits and "error" not in fits[n]
                     else None for n in ORDER]
            r4 = row_of(tiles, ["4 fit " + n[:2] for n in ORDER], cell_w, cell_h)
            draw = ImageDraw.Draw(r4)
            for i, n in enumerate(ORDER):
                if n not in fits:
                    continue
                r = fits[n]
                print(f"  fit {n}: {outline_fit.short(r)}")
                lines = [outline_fit.short(r)]
                for band, d in r.get("bands", {}).items():
                    lines.append(f"{band}: out {d['out_px']:.0f} in {d['in_px']:.0f}")
                colour = (0, 110, 0, 255) if r.get("pass") else ((200, 0, 0, 255) if r.get("gated", True) else (60, 60, 60, 255))
                for k, line in enumerate(lines):
                    draw.text((i * cell_w + 8, LABEL_H + 4 + k * 22), line, fill=colour, font=font(18))
            rows.append(r4)

    sheet = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows) + 6 * len(rows)), (90, 90, 90,
                                                                                                         255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 6
    out = Path(args.out) if args.out else mdir / "gate_sheet.png"
    sheet.convert("RGB").save(out)
    print(f"wrote {out} {sheet.size}")


if __name__ == "__main__":
    main()
