from pathlib import Path

import colorsys
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1209/standing_views.png')


def stats(rgb, name):
    mean = rgb.mean(axis=0)
    h, s, v = colorsys.rgb_to_hsv(*(mean / 255.0))
    print(f'{name}: rgb={mean.round(0)} hue={h * 360:.0f} sat={s:.2f} val={v:.2f} n={len(rgb)}')


nat = np.array(Image.open(NATIVE).convert('RGBA')).astype(float)
# legs of view 0: x 20-180, y 300-380
reg = nat[300:380, 20:180]
rgb = reg[..., :3][reg[..., 3] > 0]
purple = rgb[(rgb[:, 0] > rgb[:, 1] + 20) & (rgb[:, 2] > rgb[:, 1] + 20)]
stats(purple, 'Maestro B legs')
# mail sleeve, view 0 image-left forearm x 15-45, y 200-250
reg = nat[200:250, 10:50]
rgb = reg[..., :3][reg[..., 3] > 0]
stats(rgb, 'Maestro B sleeve')
# hood view 4 x 800-870 y 20-60
reg = nat[20:60, 800:870]
rgb = reg[..., :3][reg[..., 3] > 0]
stats(rgb, 'Maestro B hood')

img = np.array(Image.open(ROOT / 'nocloak_b' / '01_front.png').convert('RGBA')).astype(float)
reg = img[900:1150, 380:640]
rgb = reg[..., :3][reg[..., 3] > 250]
purple = rgb[(rgb[:, 0] > rgb[:, 1] + 20) & (rgb[:, 2] > rgb[:, 1] + 20)]
stats(purple, 'master B legs')
reg = img[560:620, 290:330]
rgb = reg[..., :3][reg[..., 3] > 250]
stats(rgb, 'master B sleeve')
reg = img[60:120, 470:560]
rgb = reg[..., :3][reg[..., 3] > 250]
stats(rgb, 'master B hood')
