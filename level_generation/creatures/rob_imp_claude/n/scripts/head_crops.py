"""Head retexture images from the prepared body masters (no head turnaround exists for the Imp): per view a polygon
around the head (horns, ear frills, jaw, upper neck; master pixel coordinates), everything outside made transparent,
cropped square around it with a margin and scaled to 1024 px. Also writes <out>/head_crops_check.png (the masters
with the polygons drawn). Args: <uploads dir> <out dir>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
U, O = Path(sys.argv[1]), Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)
POLY = {
    'head_front': ('01_front', [(688, 228), (862, 228), (925, 292), (880, 330), (838, 440), (800, 470), (765, 480),
                                (730, 470), (692, 440), (650, 330), (608, 292)]),
    'head_left': ('03_left', [(520, 250), (610, 250), (628, 325), (640, 400), (590, 430), (520, 445), (440, 445),
                              (375, 415), (370, 370), (420, 290)]),
    'head_back': ('02_back', [(685, 228), (850, 228), (905, 290), (860, 330), (850, 370), (690, 370), (675, 330),
                              (628, 290)]),
    'head_right': ('04_right', [(905, 255), (1000, 250), (1080, 330), (1100, 410), (1060, 450), (980, 455),
                                (920, 430), (895, 360), (890, 320)]),
}
check = []
for name, (src, poly) in POLY.items():
    im = Image.open(U / f'{src}.png').convert('RGBA')
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
    a = np.array(im); a[:, :, 3] = np.minimum(a[:, :, 3], np.array(mask)); a[a[:, :, 3] <= 8] = 0
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    s = 380                      # one scale for every view (the masters share theirs: body height 928 px in all)
    cx, cy = (max(xs) + min(xs)) // 2, (max(ys) + min(ys)) // 2
    c = Image.fromarray(a).crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((1024, 1024), Image.LANCZOS)
    c.save(O / f'{name}.png')
    v = im.convert('RGB'); ImageDraw.Draw(v).polygon(poly, outline=(0, 255, 0)); check.append(v.resize((768, 512)))
    print('CROP', name, src, (cx, cy, s))
sheet = Image.new('RGB', (1536, 1024))
for k, v in enumerate(check):
    sheet.paste(v, ((k % 2) * 768, (k // 2) * 512))
sheet.save(O / 'head_crops_check.png')
