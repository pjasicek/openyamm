"""Review r1: ear windows of every view, master above base, with y grid every 20 px (labels)."""
from PIL import Image, ImageDraw

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"
OUT = ROOT + "/reviews/work_r1"
WINS = [
    ("01_front", (330, 300, 470, 640)),
    ("01_front", (860, 300, 1000, 640)),
    ("02_back", (250, 300, 390, 640)),
    ("02_back", (800, 300, 940, 640)),
    ("03_left", (480, 300, 740, 640)),
    ("04_right", (540, 300, 800, 640)),
]
F = 2
tiles = []
for view, box in WINS:
    col = []
    for kind in ("head", "base"):
        im = Image.open(f"{ROOT}/{kind}/{view}.png").convert("RGBA")
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        c = bg.convert("RGB").crop(box)
        c = c.resize((c.width * F, c.height * F), Image.LANCZOS)
        d = ImageDraw.Draw(c)
        for yy in range(box[1], box[3], 20):
            y = (yy - box[1]) * F
            d.line([(0, y), (c.width, y)], fill=(255, 0, 0) if yy % 100 == 0 else (0, 160, 220), width=1)
            d.text((2, y + 1), str(yy), fill=(255, 255, 0))
        d.text((4, c.height - 14), f"{kind} {view}", fill=(255, 255, 255))
        col.append(c)
    tiles.append(col)
W = sum(t[0].width for t in tiles) + 8 * len(tiles)
H = tiles[0][0].height * 2 + 8
sheet = Image.new("RGB", (W, H), (0, 0, 0))
x = 0
for t in tiles:
    sheet.paste(t[0], (x, 0))
    sheet.paste(t[1], (x, t[0].height + 8))
    x += t[0].width + 8
sheet.save(f"{OUT}/ears_sheet.png")
print(sheet.size)
