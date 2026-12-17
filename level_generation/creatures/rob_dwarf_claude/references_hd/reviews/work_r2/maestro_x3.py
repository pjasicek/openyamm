import numpy as np
from PIL import Image
from pathlib import Path

N = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native")
W = Path(__file__).resolve().parent


def on_grey(im):
    bg = Image.new("RGBA", im.size, (190, 200, 190, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


for xm in ["xm1031", "xm1032", "xm1033"]:
    sv = Image.open(N / xm / "standing_views.png").convert("RGBA")
    at = Image.open(N / xm / "attack_front.png").convert("RGBA")
    sv3 = on_grey(sv.resize((sv.width * 3, sv.height * 3), Image.NEAREST))
    at3 = on_grey(at.resize((at.width * 3, at.height * 3), Image.NEAREST))
    sv3.save(W / f"maestro_{xm}_views_x3.png")
    at3.save(W / f"maestro_{xm}_attack_x3.png")
    print(xm, sv.size, at.size)
