"""Head masters resampled into one frame shared by all face work (x' = 640 on the middle line, eyes at y' = 454, chin bottom near 800, k = .283 mm per pixel):
references_head/{front,left,tq}.png, and the profile line of the left master in mm behind the nose tip -> work/profile.json."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; H = P / 'references_head'; F = 1.161; BG = (110, 110, 110)
def load(n): im = Image.open(H / n).convert('RGBA'); b = Image.new('RGBA', im.size, (*BG, 255)); return Image.alpha_composite(b, im).convert('RGB'), np.array(im)[..., 3]
def frame(im, f, cx, cy, tx, ty, size=(1280, 1254)):
    """output pixel (x', y') reads input ((x' - tx) / f + cx, (y' - ty) / f + cy)"""
    return im.transform(size, Image.AFFINE, (1 / f, 0, cx - tx / f, 0, 1 / f, cy - ty / f), Image.BICUBIC, fillcolor=BG)
fr, _ = load('01_front.png'); frame(fr, F, 628.5, 535, 640, 454).save(H / 'front.png')
le, a = load('02_profile.png'); fp = F / 1.132; yf = lambda y: 454 + (374 + (y - 328) / 1.132 - 535) * F
c = (a > 128); xs = np.array([np.argmax(r) if r.any() else -1 for r in c]); ys = np.arange(len(xs)); face = (ys > 440) & (ys < 850); tip = xs[(ys > 560) & (ys < 660)].min(); ty = ys[(ys > 560) & (ys < 660)][xs[(ys > 560) & (ys < 660)].argmin()]
frame(le, fp, tip, ty, 300, yf(ty)).save(H / 'left.png'); tq, _ = load('00_three_quarter.png'); frame(tq, 1.1, 780, 540, 640, 454).save(H / 'tq.png')
q = [[round(float(yf(y))), round(float((xs[y] - tip) * fp * .283), 1)] for y in range(440, 846, 9)]; (P / 'work/profile.json').write_text(json.dumps(q)); print('tip y', yf(ty)); print(q)
