import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures"
BASE = ROOT + "/mm6_gua_rebuild_claude/references_head"
HEAD = ROOT + "/rob_soldier_claude/references_hd/head"
OUT = HEAD + "/reviews/work_r2"

VIEWS = [("01_front", "00_front"), ("02_back", "03_back"), ("03_left", "02_left"), ("04_right", "04_right")]
TIERS = [("A", HEAD), ("B", HEAD + "/tier_b"), ("C", HEAD + "/tier_c")]
CROP = (250, 140, 1030, 1110)


def comp(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


def edges(path):
    g = Image.open(path).convert("RGBA")
    a = np.array(g)[..., 3] > 127
    lum = np.array(g.convert("L").filter(ImageFilter.GaussianBlur(2))).astype(float)
    gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1]))
    gy = np.abs(np.diff(lum, axis=0, prepend=lum[:1, :]))
    return ((gx + gy) > 14) & a


for view, bview in VIEWS:
    bpath = f"{BASE}/{bview}.png"
    imgs = [("base", comp(bpath))]
    for tier, folder in TIERS:
        imgs.append((tier, comp(f"{folder}/clean/{view}.png")))
    w = CROP[2] - CROP[0]
    h = CROP[3] - CROP[1]
    sheet = Image.new("RGB", (w * len(imgs), h), (128, 128, 128))
    for i, (name, im) in enumerate(imgs):
        c = im.crop(CROP)
        ImageDraw.Draw(c).text((8, 8), f"{name} {view}", fill=(255, 255, 0))
        sheet.paste(c, (w * i, 0))
    sheet.resize((sheet.width // 2, sheet.height // 2)).save(f"{OUT}/panel_{view}.png")
    # edge overlay: base edges red over each tier
    be = edges(bpath)
    ov = []
    for tier, folder in TIERS:
        arr = np.array(comp(f"{folder}/clean/{view}.png")).astype(float) * 0.6
        arr[be] = [255, 40, 40]
        c = Image.fromarray(arr.astype(np.uint8)).crop(CROP)
        ImageDraw.Draw(c).text((8, 8), f"{tier} {view} + base edges", fill=(255, 255, 0))
        ov.append(c)
    s2 = Image.new("RGB", (w * 3, h))
    for i, c in enumerate(ov):
        s2.paste(c, (w * i, 0))
    s2.resize((s2.width * 2 // 3, s2.height * 2 // 3)).save(f"{OUT}/edges_{view}.png")
