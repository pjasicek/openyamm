"""Face ellipse (padded pose-A frame) per man for fit_warp.py --rigid, from maskP_A's head rows:
work/men_mm6/face_rigid.json. Run from the doll folder: python men_mm6/face_box.py"""
import json
import numpy as np
from PIL import Image
out = {}
for m in 'abcdefgh':
    mk = np.asarray(Image.open(f'work/men_mm6/male{m}/poses/maskP_A.png')) > 127
    rows = np.flatnonzero(mk.any(1)); y0, y1 = rows[0], rows[-1]
    H = y1 - y0
    widths = []
    for y in range(y0, y0 + int(0.16 * H)):
        xs = np.flatnonzero(mk[y]); widths.append((y, xs[0], xs[-1]))
    # head: rows above the shoulders (width jumps). take rows y0+0.03H..y0+0.11H
    sel = [w for w in widths if y0 + 0.03 * H <= w[0] <= y0 + 0.11 * H]
    cx = float(np.median([(a + b) / 2 for _, a, b in sel]))
    hw = float(np.median([(b - a) / 2 for _, a, b in sel]))
    cy = y0 + 0.075 * H + 25  # the face middle, chin included (0.075 alone sat on the brows)
    out[m] = [round(cx), round(cy), round(hw * 0.62), 95]
    print(m, y0, y1, out[m])
json.dump(out, open('work/men_mm6/face_rigid.json', 'w'))
