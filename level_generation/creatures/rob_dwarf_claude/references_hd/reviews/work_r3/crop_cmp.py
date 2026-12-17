"""Side-by-side crops on grey: base | tier(s) | overlay. Usage: crop_cmp.py out.png view x0 y0 x1 y1 scale tierdir..."""
import sys
from pathlib import Path

from PIL import Image

REF = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd")
BASE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_claude/references_hd")
WORK = REF / "reviews" / "work_r3"

out, view = sys.argv[1], sys.argv[2]
box = tuple(int(v) for v in sys.argv[3:7])
scale = float(sys.argv[7])
tiers = sys.argv[8:]


def grey(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


ims = [grey(BASE / view).crop(box)]
for t in tiers:
    d = REF if t == "A" else REF / ("tier_" + t.lower())
    ims.append(grey(d / view).crop(box))
    ims.append(Image.open(WORK / f"ov_{t}_{view}").convert("RGB").crop(box))
ims = [i.resize((int(i.width * scale), int(i.height * scale)), Image.LANCZOS) for i in ims]
w = sum(i.width for i in ims) + 6 * (len(ims) - 1)
sheet = Image.new("RGB", (w, ims[0].height), (30, 30, 30))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 6
sheet.save(WORK / out)
