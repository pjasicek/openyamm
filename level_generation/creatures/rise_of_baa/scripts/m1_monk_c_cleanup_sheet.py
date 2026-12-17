"""Lane M1 (2026-12-12): before/after sheet of monk head C's clean-ups (nostrils raised 4 px, near-black slivers
refilled, crown specks removed). "Before" is the round-2 reviewed paint: the pretouch original with only the plan's
first op (ramp_match) applied; "after" is the current master. Crops at 2x, then the whole views at 0.4x.
Writes rob_monk_claude/references_hd/head/tier_c/cleanup_before_after.png."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from m1_touchup import EDITS  # noqa: E402

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
H = "rob_monk_claude/references_hd/head/tier_c/"
plan = json.loads((Path(__file__).with_name("m1_touchups.json")).read_text())
CROPS = [("01_front", (560, 545, 700, 665), "nostrils raised 4 px"),
         ("02_back", (780, 760, 940, 900), "sliver refilled"), ("02_back", (400, 860, 520, 960), "sliver refilled"),
         ("03_left", (380, 200, 640, 380), "crown specks, red dot"), ("04_right", (420, 140, 680, 320), "crown specks"),
         ("04_right", (200, 840, 430, 1000), "hem slivers")]


def flat(im: Image.Image) -> Image.Image:
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


before, after = {}, {}
for view in ("01_front", "02_back", "03_left", "04_right"):
    im = np.asarray(Image.open(C / H / "raw/pretouch" / f"{view}.png").convert("RGBA")).astype(np.float32)
    first = plan[H + view + ".png"][0]
    EDITS[first["op"]](im, first)
    before[view] = flat(Image.fromarray(im.round().clip(0, 255).astype(np.uint8)))
    after[view] = flat(Image.open(C / H / f"{view}.png").convert("RGBA"))

rows = []
for view, box, note in CROPS:
    w, h = (box[2] - box[0]) * 2, (box[3] - box[1]) * 2
    row = Image.new("RGB", (2 * w + 30, h + 22), (40, 40, 40))
    row.paste(before[view].crop(box).resize((w, h), Image.NEAREST), (0, 22))
    row.paste(after[view].crop(box).resize((w, h), Image.NEAREST), (w + 30, 22))
    ImageDraw.Draw(row).text((4, 4), f"{view} {box} {note}: before | after", fill=(255, 255, 0))
    rows.append(row)
full = Image.new("RGB", (8 * 502, 522), (40, 40, 40))
for i, view in enumerate(("01_front", "02_back", "03_left", "04_right")):
    full.paste(before[view].resize((502, 502)), (2 * i * 502, 20))
    full.paste(after[view].resize((502, 502)), ((2 * i + 1) * 502, 20))
    ImageDraw.Draw(full).text((2 * i * 502 + 4, 4), f"{view} before | after", fill=(255, 255, 0))
W = max(full.width, max(r.width for r in rows))
sheet = Image.new("RGB", (W, full.height + sum(r.height + 8 for r in rows)), (40, 40, 40))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height + 8
sheet.paste(full, (0, y))
out = C / H / "cleanup_before_after.png"
sheet.save(out)
print(out, sheet.size)
