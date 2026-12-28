"""Median colour of each material in the game pictures, original sprite beside candidate: tones.py -> table for day, shade and dungeon (boxes on the green dwarf of 01-close.png, x0 y0 x1 y1 in pixels)"""
import numpy as np
from pathlib import Path
from PIL import Image
I = Path(__file__).resolve().parents[2] / 'review/ingame'
S = dict(helmet=(1030, 293, 1050, 325), hide=(1140, 385, 1175, 420), horn=(1258, 285, 1275, 305), mail=(1175, 440, 1210, 470), skirt=(1230, 510, 1265, 540), cuff=(1245, 605, 1275, 615), boot=(1245, 630, 1270, 655), bracer=(1295, 470, 1315, 490), arm=(1290, 430, 1300, 445), thigh=(1165, 525, 1190, 570), belt=(1155, 480, 1185, 500), linen=(1260, 552, 1280, 562), beard=(1235, 380, 1260, 440))
S = {k: S[k] for k in S}; S['helmet'] = (1190, 300, 1220, 325)
C = dict(helmet=(1270, 290, 1300, 320), hide=(1170, 380, 1215, 425), horn=(1212, 270, 1225, 290), mail=(1180, 445, 1225, 480), skirt=(1235, 535, 1275, 570), cuff=(1280, 615, 1315, 630), boot=(1290, 645, 1320, 680), bracer=(1355, 480, 1380, 505), arm=(1110, 420, 1140, 465), thigh=(1170, 535, 1200, 580), belt=(1170, 495, 1220, 520), linen=(1262, 585, 1290, 590), beard=(1270, 400, 1310, 460))
print('%-8s' % 'sRGB', *('%-33s' % x for x in ('day: sprite, candidate, ratio', 'shade', 'dungeon')))
for k in S:
    r = []
    for s, c in (('sprite', 'group'), ('spriteshade', 'shade'), ('spritedungeon', 'dungeon')):
        m = [np.median(np.asarray(Image.open(I / f / '01-close.png').convert('RGB').crop(tuple(v - (33 if 'dungeon' in f and i % 2 else 0) for i, v in enumerate(b[k])))).reshape(-1, 3), 0) for f, b in ((s, S), (c, C))]
        r.append('%3d %3d %3d  %3d %3d %3d  x%.2f     ' % (*m[0], *m[1], m[1].sum() / max(m[0].sum(), 1)))
    print('%-8s' % k, *r)
