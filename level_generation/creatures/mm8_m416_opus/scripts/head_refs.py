"""Brings the head masters (references_hd/head_*.png) into the working frame of the face scripts: middle line x 640, nose tip y 556, 1.2 times larger, profile facing right.
Everything in face_fit.py, head.py and face.json counts in these pixels (.000283 m each). -> references_head/{front,left,right,back}.png"""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; H = P / 'references_hd'
def put(n, out, cx, cy, tx, ty, s=1.2, flip=False):
    i = Image.open(H / f'head_{n}.png').convert('RGBA'); i = Image.alpha_composite(Image.new('RGBA', i.size, (110, 110, 110, 255)), i).convert('RGB')
    if flip: i = i.transpose(Image.FLIP_LEFT_RIGHT); cx = i.width - cx
    i.transform((1254, 1254), Image.AFFINE, (1 / s, 0, cx - tx / s, 0, 1 / s, cy - ty / s), Image.BICUBIC, fillcolor=(110, 110, 110)).save(P / f'references_head/{out}.png')
put('front', 'front', 637.5, 530, 640, 556); put('left', 'left', 277, 530, 1010, 556, flip=True); put('three_quarter', 'right', 640, 530, 640, 556); put('back', 'back', 637, 530, 640, 556)
