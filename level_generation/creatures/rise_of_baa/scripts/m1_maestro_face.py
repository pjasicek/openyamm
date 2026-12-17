"""Lane M1 (2026-12-12): Maestro's front-view face as the face reference of a head job, where the body master has no
face to crop (the monk's hood void). Crops the front view's head from standing_views.png, upscales it (Lanczos) onto
grey and writes it over <head dir>/raw/input_front_head.png.

    m1_maestro_face.py <set> <x0,y0,x1,y1> <scale> <head dir>
"""
import sys
from pathlib import Path

from PIL import Image

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")

st, box, scale, out = sys.argv[1], [int(v) for v in sys.argv[2].split(",")], int(sys.argv[3]), Path(sys.argv[4])
im = Image.open(C / "rise_of_baa/native" / st / "standing_views.png").convert("RGBA").crop(box)
im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
(out / "raw").mkdir(parents=True, exist_ok=True)
bg.save(out / "raw/input_front_head.png")
print(out / "raw/input_front_head.png", bg.size)
