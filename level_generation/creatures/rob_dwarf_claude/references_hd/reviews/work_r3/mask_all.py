"""All 15 mask diffs in one sheet (each scaled to 300 px wide)."""
import subprocess
from pathlib import Path

from PIL import Image

W = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd/reviews/work_r3")
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
rows = []
for t in "ABC":
    ims = []
    for v in VIEWS:
        out = f"md_{t}_{v}"
        subprocess.run(["python3", str(W / "mask_diff.py"), t, v, out], check=True)
        ims.append(Image.open(W / out).resize((300, 450), Image.LANCZOS))
    rows.append(ims)
sheet = Image.new("RGB", (5 * 306, 3 * 456), (0, 0, 0))
for r, ims in enumerate(rows):
    for c, im in enumerate(ims):
        sheet.paste(im, (c * 306, r * 456))
sheet.save(W / "mask_sheet.png")
