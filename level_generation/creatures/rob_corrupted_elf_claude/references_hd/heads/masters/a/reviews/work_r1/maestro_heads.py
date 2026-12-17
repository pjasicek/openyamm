"""Crop Maestro's head region from each standing view and upscale, for review r1."""
import sys
from PIL import Image

NATIVE = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1049/stand"
OUT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a/reviews/work_r1"

tiles = []
for d in range(5):
    im = Image.open(f"{NATIVE}/xm1049sa{d}.png").convert("RGBA")
    bbox = im.getbbox()
    print(d, im.size, bbox)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    # head region: top 22 % of height, centred on the topmost opaque row
    top = bbox[1]
    a = im.split()[3]
    row = [x for x in range(im.width) if a.getpixel((x, top + 3)) > 0]
    cx = (min(row) + max(row)) // 2 if row else (bbox[0] + bbox[2]) // 2
    half = int(h * 0.13)
    box = (max(0, cx - half), max(0, top - 4), min(im.width, cx + half), min(im.height, top - 4 + 2 * half + 10))
    crop = im.crop(box)
    bg = Image.new("RGBA", crop.size, (128, 128, 128, 255))
    bg.alpha_composite(crop)
    tiles.append(bg.resize((crop.width * 6, crop.height * 6), Image.NEAREST))

W = sum(t.width for t in tiles) + 10 * len(tiles)
H = max(t.height for t in tiles)
sheet = Image.new("RGB", (W, H), (90, 90, 90))
x = 0
for t in tiles:
    sheet.paste(t.convert("RGB"), (x, 0))
    x += t.width + 10
sheet.save(f"{OUT}/maestro_heads.png")
print(sheet.size)
