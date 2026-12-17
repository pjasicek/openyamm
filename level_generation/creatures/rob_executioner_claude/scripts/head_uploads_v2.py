#!/usr/bin/env python3
"""Executioner head masters (L1, references_hd/head/, after the three-reviewer gate) -> Meshy uploads uploads/head2/:
alpha >= 240 -> 255, < 8 -> 0, RGB 0 under alpha 0 (the devil's review notes). Prints per view the alpha counts and
the IoU of the cleaned alpha with L2's input render (the mesh Meshy paints). Usage: head_uploads_v2.py"""
from pathlib import Path
import numpy as np
from PIL import Image
E = Path(__file__).resolve().parents[1]
H = E / 'references_hd' / 'head'; O = E / 'uploads' / 'head2'; O.mkdir(parents=True, exist_ok=True)
for v in ('01_front', '03_left', '02_back', '04_right', '00_three_quarter'):
    a = np.asarray(Image.open(H / f'{v}.png').convert('RGBA')).copy()
    al = a[..., 3]
    partial = int(((al > 0) & (al < 255)).sum())
    al[al >= 240] = 255; al[al < 8] = 0
    a[al == 0, :3] = 0
    r = np.asarray(Image.open(H / 'input_renders' / f'{v}.png').convert('RGBA'))[..., 3] > 127
    m = al > 127
    iou = (m & r).sum() / max((m | r).sum(), 1)
    Image.fromarray(a).save(O / f'{v}.png')
    print(f'{v:17s} {a.shape[1]}x{a.shape[0]} partial alpha before {partial} after {int(((al > 0) & (al < 255)).sum())}'
          f'  IoU with the input render {iou:.3f}')
