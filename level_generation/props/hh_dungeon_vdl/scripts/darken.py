#!/usr/bin/env python3
"""The darker ivory for lane V-DL's bone decorations (make_bones.py DARKEN; run before it)."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
TEX = HERE.parents[3] / 'output/hesper_hive/root/worlds/hesper/textures_x2'
(HERE.parent / 'work').mkdir(exist_ok=True)
for name, f in {'hh_ivory': 0.82, 'hh_forgeir': 0.55}.items():
    Image.eval(Image.open(TEX / f'{name}.png').convert('RGB'), lambda v: int(v * f)).save(HERE.parent / 'work' / f'{name}_dark.png')
