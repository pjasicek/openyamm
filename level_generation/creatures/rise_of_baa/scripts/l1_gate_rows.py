#!/usr/bin/env python3
"""Lane L1 helper: a labelled gate sheet of rows of images over grey 128 (each image fitted into a square tile), for
the orchestrator's check of paint-only masters beside renders and Maestro's frames.

    python3 l1_gate_rows.py <out.png> <tile px> "<row label>|<png>,<png>,..." ["<row label>|..." ...]

A row may also be a single wide image (one png): it is scaled to the sheet's width.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
tile = int(sys.argv[2])
rows = [r.split("|", 1) for r in sys.argv[3:]]
ncol = max(len(files.split(",")) for _, files in rows)
gap = 6
label_h = 26
width = ncol * tile + (ncol - 1) * gap
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
except OSError:
    font = ImageFont.load_default()
blocks = []
for label, files in rows:
    files = files.split(",")
    if len(files) == 1 and ncol > 1:
        im = Image.open(files[0]).convert("RGBA")
        h = round(im.height * width / im.width)
        bg = Image.new("RGBA", (width, h), (128, 128, 128, 255))
        bg.alpha_composite(im.resize((width, h), Image.LANCZOS))
        row = bg
    else:
        row = Image.new("RGBA", (width, tile), (40, 40, 40, 255))
        for i, f in enumerate(files):
            im = Image.open(f).convert("RGBA")
            s = tile / max(im.width, im.height)
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            bg = Image.new("RGBA", (tile, tile), (128, 128, 128, 255))
            bg.alpha_composite(im, ((tile - im.width) // 2, (tile - im.height) // 2))
            row.paste(bg, (i * (tile + gap), 0))
    blocks.append((label, row))
H = sum(label_h + r.height + gap for _, r in blocks)
sheet = Image.new("RGB", (width, H), (30, 30, 30))
d = ImageDraw.Draw(sheet)
y = 0
for label, row in blocks:
    d.text((6, y + 3), label, fill=(240, 240, 240), font=font)
    y += label_h
    sheet.paste(row.convert("RGB"), (0, y))
    y += row.height + gap
sheet.save(out)
print(out, sheet.size)
