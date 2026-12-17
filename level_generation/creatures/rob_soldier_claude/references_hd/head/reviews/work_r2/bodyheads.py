import numpy as np
from PIL import Image, ImageDraw

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd"
OUT = ROOT + "/head/reviews/work_r2"
TIERS = [("A", ROOT, ROOT + "/head/clean"), ("B", ROOT + "/tier_b", ROOT + "/head/tier_b/clean"),
         ("C", ROOT + "/tier_c", ROOT + "/head/tier_c/clean")]


def comp(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


tiles = []
for tier, body, head in TIERS:
    for fn in ("01_front.png", "00_three_quarter.png", "03_left.png", "02_back.png"):
        im = Image.open(f"{body}/{fn}").convert("RGBA")
        a = np.array(im)[..., 3] > 127
        ys, xs = np.nonzero(a)
        top = ys.min()
        # head region: top 15 % of figure height, centred on the columns at that band
        h = ys.max() - top
        band = a[top:top + int(h * 0.14)]
        bx = np.nonzero(band.any(0))[0]
        cx = (bx.min() + bx.max()) // 2
        box = (cx - 110, top - 10, cx + 110, top + int(h * 0.15))
        c = comp(f"{body}/{fn}").crop(box).resize((300, 300 * (box[3] - box[1]) // 220))
        ImageDraw.Draw(c).text((4, 4), f"{tier} body {fn[:-4]}", fill=(255, 255, 0))
        tiles.append(c)
    hc = comp(f"{head}/01_front.png").crop((250, 140, 1030, 1110)).resize((300, 373))
    ImageDraw.Draw(hc).text((4, 4), f"{tier} head master", fill=(255, 255, 0))
    tiles.append(hc)
cols = 5
th = max(t.height for t in tiles)
sheet = Image.new("RGB", (300 * cols, th * 3), (60, 60, 60))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 300, (i // cols) * th))
sheet.save(f"{OUT}/body_heads.png")
