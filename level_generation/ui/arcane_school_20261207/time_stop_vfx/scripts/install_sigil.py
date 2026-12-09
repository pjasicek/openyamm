"""Installs Time Stop's great clock sigil (masters/sigil_great_clock.png, a Codex line mask, CODEX_BRIEF.md) as the
HUD picture assets_dev/engine/icons_x2/time_stop_sigil.png: white, its alpha the line thickened by a pixel plus a soft
glow round it (the world's screen pass burns it in light, fs_cinematic_grading TIME_STOP).

Written by temp file and rename (assets_dev files may be hard-linked into review mirrors).

python3 -I install_sigil.py
"""
import os
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[3]
MASTER = HERE / 'masters' / 'sigil_great_clock.png'
TARGET = REPO / 'assets_dev' / 'engine' / 'icons_x2' / 'time_stop_sigil.png'
SIZE = 1024

mask = Image.open(MASTER).convert('L').resize((SIZE, SIZE), Image.LANCZOS)
line = mask.filter(ImageFilter.MaxFilter(3))
glow = line.filter(ImageFilter.GaussianBlur(6)).point(lambda value: min(255, int(value * 1.6)))
alpha = ImageChops.lighter(line, glow.point(lambda value: value // 2))
white = Image.new('L', (SIZE, SIZE), 255)
picture = Image.merge('RGBA', (white, white, white, alpha))
temp = TARGET.with_suffix('.png.tmp')
picture.save(temp, format='PNG', optimize=True)
os.chmod(temp, 0o644)
os.replace(temp, TARGET)
print('installed', TARGET)
