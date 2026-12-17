"""Median colour of opaque body pixels: Maestro sets vs masters."""
import colorsys
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
FILES = {
    'Maestro C xm1042': ROOT + '/rise_of_baa/native/xm1042/standing_views.png',
    'Master C 01': ROOT + '/rob_fire_elemental_claude/references_hd/tier_c/01_front.png',
    'Master C 02': ROOT + '/rob_fire_elemental_claude/references_hd/tier_c/02_back.png',
    'Maestro B xm1041': ROOT + '/rise_of_baa/native/xm1041/standing_views.png',
    'Master B 01': ROOT + '/rob_fire_elemental_claude/references_hd/tier_b/01_front.png',
    'Maestro A xm1040': ROOT + '/rise_of_baa/native/xm1040/standing_views.png',
    'Master A 01': ROOT + '/rob_fire_elemental_claude/references_hd/01_front.png',
}
for name, path in FILES.items():
    im = np.array(Image.open(path).convert('RGBA')).astype(np.float32)
    m = im[..., 3] >= 200
    rgb = im[..., :3][m] / 255.0
    v = rgb.max(axis=1)
    # body tone: exclude the brightest 15 % (cracks, glow)
    keep = v <= np.percentile(v, 85)
    med = np.median(rgb[keep], axis=0)
    h, s, val = colorsys.rgb_to_hsv(*med)
    print(f'{name:18s} median RGB {tuple(int(c * 255) for c in med)} hue {h * 360:.0f} sat {s:.2f} val {val:.2f}')
    if name.startswith('Maestro C') or name.startswith('Master C'):
        hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb[keep][::50]])
        print(f'   hue quartiles {np.percentile(hsv[:, 0] * 360, [25, 50, 75]).round()}')
