"""far_strip.py [flat]: the attack in motion, every far level under LOD0 at the largest size the game shows it (software renderer, painted, four samples a pixel) -> review/far/3_attack_motion_<level>.png; LOD2 enlarged 2 times, LOD3 4 times."""
import numpy as np
from PIL import Image, ImageDraw
from far_view import *
from multiprocessing import Pool
import sys; PLAIN = 'flat' in sys.argv; level = flat if PLAIN else level; at, N, JX, SWJ = poser(('Attack',)); S = 2.6; F = (3, 7, 11, 14, 16, 18, 20, 24, 30, 36)
def cell(a):
    l, lv, f = a; px = int(round(S * {1: 550, 2: 220, 3: 88}[l] / 1.9)); R, p = at('Attack', f); c = np.array([p[0][0] - .1, p[0][1] - .1, 1.05]); m = level(lv); im = picture(m, [pose(x, R, p, JX, SWJ) for x in m], 35, 5, c, S, px, 4 if l > 1 else 2)[0]; z = {1: 1, 2: 2, 3: 4}[l]
    return np.asarray(Image.fromarray((enc(np.clip(im, 0, 1)) * 255).astype('u1')).resize((px * z,) * 2, 0))
if __name__ == '__main__':
    with Pool(6) as P_:
        for l in (1, 2, 3):
            fr = F[::2] if l == 1 else F; r = P_.map(cell, [(l, lv, f) for lv in (0, l) for f in fr], 1); n = len(fr); o = Image.fromarray(np.vstack([np.hstack(r[:n]), np.hstack(r[n:])])); d = ImageDraw.Draw(o); h = r[0].shape[0]
            for i, f in enumerate(fr): d.text((i * h + 6, 4), f'LOD0 f{f}', fill=(120, 0, 0)); d.text((i * h + 6, h + 4), f'LOD{l} f{f}', fill=(120, 0, 0))
            o.save(Path(__file__).resolve().parents[1] / (f'review/reduce/attack_shapes_{l}.png' if PLAIN else f'review/far/3_attack_motion_{l}.png')); print(l, o.size, flush=True)
