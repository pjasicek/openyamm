"""Head masters resampled into one frame shared by all face work (x' = 640 on the middle line, nose tip at y' = 556, eyes 442, chin bottom near 804, k = .283 mm per pixel):
references_head/{front,left,tq}.png, and the profile line of the left master in mm behind the nose tip -> work/profile.json."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; H = P / 'references_head'; F, FP = 1., 1.; BG = (110, 110, 110)
def load(n): im = Image.open(H / n).convert('RGBA'); b = Image.new('RGBA', im.size, (*BG, 255)); return Image.alpha_composite(b, im).convert('RGB'), np.array(im)[..., 3]
def frame(im, f, cx, cy, tx, ty, size=(1280, 1254)):
    """output pixel (x', y') reads input ((x' - tx) / f + cx, (y' - ty) / f + cy)"""
    return im.transform(size, Image.AFFINE, (1 / f, 0, cx - tx / f, 0, 1 / f, cy - ty / f), Image.BICUBIC, fillcolor=BG)
if __name__ == '__main__':
    fr, _ = load('00_front.png'); A = frame(fr, F, 617, 582, 640, 556); A.save(H / 'front.png'); le, a = load('02_left.png'); B = frame(le, FP, 193, 589, 300, 556); B.save(H / 'left.png'); tq, _ = load('01_three_quarter.png'); frame(tq, F, 500, 592, 640, 556).save(H / 'tq.png')
    c = a > 128; xs = [int(np.argmax(r)) if r.any() else -1 for r in c]; q = [[y - 33, round((xs[y] - 193) * .283, 1)] for y in range(400, 846, 9)]; (P / 'work/profile.json').write_text(json.dumps(q)); print(q)
    from PIL import ImageDraw
    for im, bx, n in ((A, (380, 360, 900, 830), 'grid_front'), (B, (260, 360, 720, 830), 'grid_left')):
        k = 3; o = im.crop(bx).resize(((bx[2] - bx[0]) * k, (bx[3] - bx[1]) * k), Image.LANCZOS); g = ImageDraw.Draw(o)
        for x in range(bx[0], bx[2], 20): X = (x - bx[0]) * k; g.line([(X, 0), (X, o.size[1])], fill=(255, 255, 0) if x % 100 == 0 else (90, 200, 220), width=1); g.text((X + 2, 2), str(x), fill=(255, 255, 255))
        for y in range(bx[1], bx[3], 20): Y = (y - bx[1]) * k; g.line([(0, Y), (o.size[0], Y)], fill=(255, 255, 0) if y % 100 == 0 else (90, 200, 220), width=1); g.text((2, Y + 1), str(y), fill=(255, 255, 255))
        o.save(P / f'work/tmp/{n}.png')
