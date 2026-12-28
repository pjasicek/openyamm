"""Head turned to the engine's limits. turns.py <out.png> role:frame ... : each row one frame; columns (25,15) (-25,15) (25,-15) (-25,-15), from the front quarter and from behind"""
import sys
sys.argv, args = sys.argv[:1], sys.argv[1:]
from posed import *
from tint import colours
def turn(p, r, a, b):
    p, r = p.copy(), r.copy(); H, Jw = J.index('B_Head'), J.index('Jaw'); Q = fit.ry(a) @ fit.rx(b); o = p[H].copy(); r[H] = Q @ r[H]; r[Jw] = Q @ r[Jw]; p[Jw] = o + Q @ (p[Jw] - o); return p, r
if __name__ == '__main__':
    d = dict(np.load(P / 'work/c/M440.npz')); col = colours(d['mat'], .45); jobs = [a.split(':') for a in args[1:]]; w, h = 330, 330; s = Image.new('RGB', (w * 8, h * len(jobs)))
    for y, (role, i) in enumerate(jobs):
        p, r = clip(role); i = int(i)
        for x, (a, b) in enumerate([(25, 15), (-25, 15), (25, -15), (-25, -15)]):
            pp, rr = turn(p[i], r[i], a, b); v = fit.skinned(d['vb'] / 1000, d['j'], d['w'], pp, rr) * 1000; n = fit.turned(d['n'], d['j'], d['w'], rr)
            for k, az in enumerate((35, 155)): im = draw(v, d['f'], az, pp[J.index('B_Head')] * 1000 + A([0, -20, 0]), 640, (w, h), frgb=col, nrm=n); ImageDraw.Draw(im).text((4, 4), f'{role} {i} yaw {a} pitch {b}', fill=(255, 240, 160)); s.paste(im, (w * (x + 4 * k), h * y))
    s.save(args[0])
