import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'mm7_m282_claude/references_hd/'
PRJ = ROOT + 'rob_water_spirit_claude/references_hd/'
OUT = PRJ + 'reviews/work_r2/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': PRJ, 'B': PRJ + 'tier_b/', 'C': PRJ + 'tier_c/'}

for view in VIEWS:
    b = np.array(Image.open(BASE + view + '.png').convert('RGBA'))[..., 3] > 127
    edge = b & ~ndimage.binary_erosion(b, iterations=2)
    for t, d in TIERS.items():
        a = np.array(Image.open(d + view + '.png').convert('RGBA'))
        al = a[..., 3:4] / 255.0
        comp = a[..., :3] * al + np.array([60, 60, 60]) * (1 - al)
        comp = comp.astype(np.uint8)
        comp[edge] = (255, 40, 40)
        # band line marker
        y = int(0.47 * a.shape[0])
        comp[y, ::8] = (255, 255, 0)
        Image.fromarray(comp).save(OUT + f'ct_{t}_{view}.png')
        m = a[..., 3] > 127
        hb = int(0.35 * m.shape[0])
        lo = slice(int(0.47 * m.shape[0]), None)
        mid = slice(hb, int(0.47 * m.shape[0]))
        def iou(s):
            return (m[s] & b[s]).sum() / max(1, (m[s] | b[s]).sum())
        # base coverage in mid band: fraction of tier pixels inside base
        inside = (m[mid] & b[mid]).sum() / max(1, m[mid].sum())
        print(view, t, 'lower IoU %.3f  mid(0.35-0.47) IoU %.3f tier-inside-base %.3f' % (iou(lo), iou(mid), inside))
