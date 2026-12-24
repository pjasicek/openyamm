"""Head beside the master at the same scale: front, three-quarter, side. python face_sheet.py -> work/clay/face_sheet.png"""
import numpy as np
from PIL import Image
import body, fast
from mh import *
B, F, J, n, W = body.build(log=False); S1, F1 = subdivide(NB, F.tolist()); v = S1 @ B; f = tris(F1); col = np.tile([.46, .42, .39], (len(f), 1)); R = P.parent / 'mm7_m218_claude/references_head'; H = 760; m = .30; e = J['eye.L'][0]; rows = [[], []]
for k, (pic, ex, ey, px, az) in enumerate((('01_front', 658, 606, 2528, 0), ('00_three_quarter', 640, 612, 2528, -38), ('02_profile', 800, 627, 2381, -90))):
    im = Image.open(R / (pic + '.png')).convert('RGBA'); bg = Image.new('RGBA', im.size, (90, 96, 104, 255)); im = Image.alpha_composite(bg, im).convert('RGB'); h = m * px; im = im.crop((int(ex - h / 2), int(ey - h * .42), int(ex + h / 2), int(ey + h * .58))).resize((H, H), 3); rows[0].append(np.asarray(im) / 255.); r, u, d = fast.view_axes(az, 0); at = np.array([0, -.075, e[2]]) - u * m * .08
    if k == 2: at = np.array([0, -.062, e[2]]) - u * m * .08
    rows[1].append(fast.draw(v, f, col, az, 0, at, m, H, 2))
fast.save(rows, P / 'work/clay/face_sheet.png')
