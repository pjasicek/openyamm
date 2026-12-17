from pathlib import Path
import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head')
OUT = HEAD / 'reviews' / 'work_r3'
im = Image.open(HEAD / '01_front.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
c = Image.alpha_composite(bg, im).convert('RGB')
c.crop((420, 440, 840, 760)).resize((840, 640), Image.LANCZOS).save(OUT / 'front_cheeks_x2.png')
# ears / sides of front at hair edges, plus holes overlay
holes = Image.open(OUT / 'holes_01_front.png')
ov = c.copy()
red = Image.new('RGB', c.size, (255, 0, 0))
ov.paste(red, (0, 0), holes.point(lambda v: 255 if v else 0))
ov.resize((627, 627)).save(OUT / 'front_holes_overlay_half.png')
c.crop((780, 380, 1000, 720)).resize((440, 680), Image.LANCZOS).save(OUT / 'front_left_ear_x2.png')
c.crop((250, 380, 470, 720)).resize((440, 680), Image.LANCZOS).save(OUT / 'front_right_ear_x2.png')
