import numpy as np
from PIL import Image, ImageDraw

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures"
BASE = ROOT + "/mm6_gua_rebuild_claude/references_head"
HEAD = ROOT + "/rob_soldier_claude/references_hd/head"
OUT = HEAD + "/reviews/work_r2"
SETS = [("base", BASE, {"01_front": "00_front", "03_left": "02_left", "04_right": "04_right"}),
        ("A", HEAD + "/clean", None), ("B", HEAD + "/tier_b/clean", None), ("C", HEAD + "/tier_c/clean", None)]
CROPS = {"01_front": (380, 480, 880, 700), "03_left": (260, 440, 620, 760), "04_right": (640, 420, 980, 740)}


def comp(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


rows = []
for name, folder, remap in SETS:
    tiles = []
    for view, box in CROPS.items():
        fn = remap[view] if remap else view
        c = comp(f"{folder}/{fn}.png").crop(box)
        ImageDraw.Draw(c).text((4, 4), f"{name} {view}", fill=(255, 255, 0))
        tiles.append(c)
    w = sum(t.width for t in tiles)
    h = max(t.height for t in tiles)
    row = Image.new("RGB", (w, h), (60, 60, 60))
    x = 0
    for t in tiles:
        row.paste(t, (x, 0))
        x += t.width
    rows.append(row)
sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height
sheet.save(f"{OUT}/faces.png")

b = np.array(Image.open(f"{HEAD}/tier_b/clean/01_front.png").convert("RGBA"))
print("B front corner rgba", b[0:6, 0:6].reshape(-1, 4)[:12].tolist())
for f in ("00_front", "02_left"):
    a = np.array(Image.open(f"{BASE}/{f}.png").convert("RGBA"))[..., 3]
    print(f, "base opaque hist", np.histogram(a[a > 127], bins=[128, 240, 250, 254, 255, 256])[0].tolist())
