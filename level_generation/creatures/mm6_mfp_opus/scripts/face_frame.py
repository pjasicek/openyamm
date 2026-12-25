"""Head masters resampled into one frame shared by all face work (x' = 640 on the middle line, nose tip at y' = 556, eyes 442, chin bottom near 804, k = .283 mm per pixel):
references_head/{front,left,tq}.png, and the profile line of the left master in mm behind the nose tip -> work/profile.json."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; H = P / 'references_head'; F, FP = .92, .993; BG = (110, 110, 110)
def load(n): im = Image.open(H / n).convert('RGBA'); b = Image.new('RGBA', im.size, (*BG, 255)); return Image.alpha_composite(b, im).convert('RGB'), np.array(im)[..., 3]
def frame(im, f, cx, cy, tx, ty, size=(1280, 1254)):
    """output pixel (x', y') reads input ((x' - tx) / f + cx, (y' - ty) / f + cy)"""
    return im.transform(size, Image.AFFINE, (1 / f, 0, cx - tx / f, 0, 1 / f, cy - ty / f), Image.BICUBIC, fillcolor=BG)
if __name__ == '__main__':
    fr, _ = load('01_front.png'); frame(fr, F, 629.5, 586, 640, 556).save(H / 'front.png'); le, a = load('03_left.png'); frame(le, FP, 246, 568, 300, 556).save(H / 'left.png'); tq, _ = load('00_three_quarter.png'); frame(tq, F, 716, 588, 640, 556).save(H / 'tq.png')
    c = a > 128; xs = [int(np.argmax(r)) if r.any() else -1 for r in c]; q = [[round(556 + (y - 568) * FP, 1), round((xs[y] - 246) * FP * .283, 1)] for y in range(300, 828, 9)]; (P / 'work/profile.json').write_text(json.dumps(q)); print(q)
