#!/usr/bin/env python3
"""Copy the gated HD masters into references_hd/ under the Astra route names (08 = mirrored right profile)."""
import shutil
from pathlib import Path
from PIL import Image, ImageOps

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
SRC_B = C / 'mm7_m362_claude/references_hd'
SRC_H = C / 'mm7_m362_claude/references_head'
DST = C / 'mm7_m362_astra/references_hd'
DST.mkdir(exist_ok=True)
for name in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    shutil.copyfile(SRC_B / f'{name}.png', DST / f'{name}.png')
shutil.copyfile(SRC_H / '00_front.png', DST / '06_head_front.png')
shutil.copyfile(SRC_H / '01_three_quarter.png', DST / '07_head_three_quarter.png')
shutil.copyfile(SRC_H / '02_profile.png', DST / '10_head_right.png')
shutil.copyfile(SRC_H / '03_back.png', DST / '09_head_back.png')
ImageOps.mirror(Image.open(SRC_H / '02_profile.png')).save(DST / '08_head_left.png')
print(sorted(p.name for p in DST.iterdir()))
