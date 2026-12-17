"""Review r1: luminance along the centre column (front) and a crop of the chin region with fine grid."""
import numpy as np
from PIL import Image, ImageDraw

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"
OUT = ROOT + "/reviews/work_r1"

for kind in ("head", "base"):
    im = np.array(Image.open(f"{ROOT}/{kind}/01_front.png").convert("RGBA")).astype(float)
    lum = im[..., :3].mean(axis=2)
    col = lum[:, 655:670].mean(axis=1)
    print(kind, "centre column luminance y=650..950 step 5:")
    print(" ".join(f"{y}:{col[y]:.0f}" for y in range(650, 950, 5)))

grey = (128, 128, 128, 255)
tiles = []
for kind in ("head", "base"):
    im = Image.open(f"{ROOT}/{kind}/01_front.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, grey)
    bg.alpha_composite(im)
    c = bg.convert("RGB").crop((450, 680, 880, 960)).resize((860, 560), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for yy in range(700, 960, 20):
        y = (yy - 680) * 2
        d.line([(0, y), (860, y)], fill=(255, 0, 0) if yy % 100 == 0 else (0, 200, 255), width=1)
        d.text((2, y + 1), str(yy), fill=(255, 255, 0))
    tiles.append(c)
sheet = Image.new("RGB", (1730, 560))
sheet.paste(tiles[0], (0, 0))
sheet.paste(tiles[1], (870, 0))
sheet.save(f"{OUT}/chin_front.png")
