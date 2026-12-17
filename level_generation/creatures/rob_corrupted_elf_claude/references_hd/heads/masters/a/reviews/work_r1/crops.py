"""Review r1: face crops master | base | blend with a 25 px grid, per view."""
import sys
from PIL import Image, ImageDraw

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"
OUT = ROOT + "/reviews/work_r1"
view = sys.argv[1]
box = tuple(int(v) for v in sys.argv[2].split(","))
tag = sys.argv[3] if len(sys.argv) > 3 else "face"

grey = (128, 128, 128, 255)


def comp(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, grey)
    bg.alpha_composite(im)
    return bg.convert("RGB")


m = comp(f"{ROOT}/head/{view}.png").crop(box)
b = comp(f"{ROOT}/base/{view}.png").crop(box)
bl = Image.blend(m, b, 0.5)
w, h = m.size
sheet = Image.new("RGB", (w * 3 + 20, h), (0, 0, 0))
for i, im in enumerate((m, b, bl)):
    d = ImageDraw.Draw(im)
    for y in range(0, h, 25):
        yy = y + box[1]
        if yy % 50 == 0:
            d.line([(0, y), (w, y)], fill=(255, 0, 0) if yy % 100 == 0 else (0, 200, 255), width=1)
    for x in range(0, w, 25):
        xx = x + box[0]
        if xx % 100 == 0:
            d.line([(x, 0), (x, h)], fill=(255, 0, 0), width=1)
    sheet.paste(im, (i * (w + 10), 0))
sheet.save(f"{OUT}/crop_{tag}_{view}.png")
print(sheet.size)
