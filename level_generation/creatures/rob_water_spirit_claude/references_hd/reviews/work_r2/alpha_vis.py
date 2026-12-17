import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'mm7_m282_claude/references_hd/'
PRJ = ROOT + 'rob_water_spirit_claude/references_hd/'
OUT = PRJ + 'reviews/work_r2/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': PRJ, 'B': PRJ + 'tier_b/', 'C': PRJ + 'tier_c/'}

for view in VIEWS:
    b = np.array(Image.open(BASE + view + '.png').convert('RGBA'))[..., 3] > 127
    for t, d in TIERS.items():
        a = np.array(Image.open(d + view + '.png').convert('RGBA'))
        al = a[..., 3]
        hist = np.histogram(al, bins=[0, 1, 32, 128, 224, 255, 256])[0]
        print(view, t, 'alpha hist [0,1-31,32-127,128-223,224-254,255]', hist.tolist())
        m = al > 127
        # overlay: base only = red, tier only = green, both = grey; semi-alpha = blue tint
        vis = np.zeros(al.shape + (3,), np.uint8)
        vis[b & m] = (110, 110, 110)
        vis[b & ~m] = (255, 40, 40)
        vis[~b & m] = (40, 255, 40)
        faint = (al > 0) & (al <= 127)
        vis[faint & ~b] = (60, 60, 255)
        Image.fromarray(vis).save(OUT + f'ov_{t}_{view}.png')
        # composite on magenta to reveal halo
        rgb = a[..., :3].astype(float)
        f = al[..., None] / 255.0
        bg = np.array([255, 0, 255], float)
        comp = (rgb * f + bg * (1 - f)).astype(np.uint8)
        Image.fromarray(comp).save(OUT + f'mag_{t}_{view}.png')
