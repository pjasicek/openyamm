"""Lane L1, 2026-12-11 (L2's request: Archdevil Executioner head masters on L2's head renders).
Maestro's xm1024 head, front / 3/4 / profile (standing frames sa0-sa2, head at x 40-200, y 35-135 of 256x392),
enlarged 4x nearest-neighbour onto grey, side by side: references_hd/head/raw/maestro_xm1024_heads_x4.png.
"""
from pathlib import Path

from PIL import Image

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
NAT = C / "rise_of_baa/native/xm1024/stand"
OUT = C / "rob_executioner_claude/references_hd/head/raw/maestro_xm1024_heads_x4.png"
tiles = []
for n in ("xm1024sa0.png", "xm1024sa1.png", "xm1024sa2.png"):
    im = Image.open(NAT / n).convert("RGBA").crop((40, 35, 200, 135))
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tiles.append(bg.convert("RGB").resize((im.width * 4, im.height * 4), Image.NEAREST))
sheet = Image.new("RGB", (sum(t.width for t in tiles) + 16 * 2, tiles[0].height), (60, 60, 60))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 16
OUT.parent.mkdir(parents=True, exist_ok=True)
sheet.save(OUT)
print(OUT, sheet.size)
