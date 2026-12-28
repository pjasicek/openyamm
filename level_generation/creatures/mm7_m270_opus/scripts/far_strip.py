"""far_strip.py [Clip]: the attack (or another clip) in motion, every far level under LOD0 at the largest size the game shows it, painted -> review/far/motion_<clip>_<level>.png; LOD2 enlarged 2 times, LOD3 4 times."""
from multiprocessing import Pool
from far_view import *
K = sys.argv[1] if len(sys.argv) > 1 else 'Attack'; S = 2.5; F = dict(Attack=(3, 8, 11, 13, 16, 19, 22, 25, 31, 38), Jog=range(0, 19, 2), Walking=range(0, 30, 3), Death=(4, 10, 16, 20, 24, 28, 32, 38, 44, 54))[K]; D = P / 'review/far'
def cell(a):
    l, lv, f = a; px = int(round(S * {1: 550, 2: 220, 3: 88}[l] / 1.9)); R, p = at(K, f); m = level(lv); im = picture(m, [pose(x, R, p) for x in m], 40, 5, centre(p) + [0, 0, .02 if p[NM.index('B_Pelvis')][2] > .5 else -.35], S, px, 4 if l > 1 else 2)[0]; z = {1: 1, 2: 2, 3: 4}[l]
    return np.asarray(Image.fromarray((enc(np.clip(im, 0, 1)) * 255).astype('u1')).resize((px * z,) * 2, 0))
if __name__ == '__main__':
    D.mkdir(parents=True, exist_ok=True)
    with Pool(6) as po:
        for l in (1, 2, 3):
            fr = list(F)[::2] if l == 1 else list(F); r = po.map(cell, [(l, lv, f) for lv in (0, l) for f in fr], 1); n = len(fr); o = Image.fromarray(np.vstack([np.hstack(r[:n]), np.hstack(r[n:])])); d = ImageDraw.Draw(o); h = r[0].shape[0]
            for i, f in enumerate(fr): d.text((i * h + 6, 4), f'LOD0 f{f}', fill=(255, 235, 120)); d.text((i * h + 6, h + 4), f'LOD{l} f{f}', fill=(255, 235, 120))
            o.save(D / f'motion_{K}_{l}.png'); print(l, o.size, flush=True)
