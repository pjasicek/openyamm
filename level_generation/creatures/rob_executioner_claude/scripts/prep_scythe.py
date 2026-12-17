#!/usr/bin/env python3
"""Scythe Meshy uploads from references_hd/prop_scythe (00 three-quarter, 01 face, 02 edge; reviewers r1-r3):
alpha < 16 -> 0, >= 240 -> 255, partial alpha more than 3 px from the solid prop cleared, RGB zeroed under alpha 0;
00 is drawn about 1.3x the scale of 01/02: scaled by 1/1.3 about its bounding-box centre onto the same canvas.
The blade is lengthened (about 1.5x from its root) later, on the mesh with its UVs, not in the images.
Args: <prop_scythe dir> <out dir>"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
rep = {}
for n in ('00_three_quarter', '01_face', '02_edge'):
    im = Image.open(src / f'{n}.png').convert('RGBA')
    if n == '00_three_quarter':
        bb = im.getchannel('A').point(lambda v: 255 if v >= 16 else 0).getbbox()
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        s = 1 / 1.3
        small = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
        canvas = Image.new('RGBA', im.size, (0, 0, 0, 0))
        canvas.paste(small, (round(cx - cx * s), round(cy - cy * s)))
        im = canvas; rep[n] = {'scaled': round(s, 4), 'about': [cx, cy]}
    a = np.asarray(im).astype(np.float32); al = a[..., 3]
    solid = (al >= 240).astype(np.uint8) * 255
    near = np.asarray(Image.fromarray(solid).filter(ImageFilter.MaxFilter(7))) > 0
    al = np.where(al >= 240, 255, al); al = np.where(al < 16, 0, al); al = np.where((al < 255) & ~near, 0, al)
    a[..., 3] = al; a[..., :3][al == 0] = 0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(out / f'{n}.png')
    rep.setdefault(n, {}).update(bbox=list(Image.fromarray(al.astype(np.uint8)).getbbox() or []), solid=int((al == 255).sum()))
json.dump(rep, open(out / 'prep_report.json', 'w'), indent=1)
print(json.dumps(rep))
