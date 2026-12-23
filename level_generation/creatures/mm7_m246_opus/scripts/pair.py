"""pair.py <out name> <clip:time,...> <views az/el,...> <joint or x,y,z> <size> [S]: installed (work/before_stance) above, candidate below, clay colours, front faces only."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import numpy as np, geo; from geo import P, ix, render; from PIL import Image, ImageDraw
o, mo, vw, at, size = sys.argv[1:6]; S = int(sys.argv[6]) if len(sys.argv) > 6 else 420; new = (np.load(P / 'work/rig.npz'), np.load(P / 'work/clips.npz')); old = (np.load(P / 'work/before_stance/rig.npz'), np.load(P / 'work/before_stance/clips.npz')); im = []
for tag, (g, C) in (('old', old), ('new', new)):
    geo.V, geo.W, geo.BR, geo.Bp = g['v'], g['w'], g['R'], g['pos']; row = []
    for m in mo.split(','):
        k, t = m.split(':'); f = min(round(float(t) * 30), len(C[k + '|R']) - 1); R, p = C[k + '|R'][f], C[k + '|p'][f]; b, s = geo.skin(R, p); c = p[ix[at]] if at in ix else np.array([p[ix['B_Pelvis']][0], p[ix['B_Pelvis']][1], float(at)])
        for v in vw.split(','): i = Image.fromarray((render(b, s, *map(float, v.split('/')), c, float(size), S) * 255).astype('u1')); ImageDraw.Draw(i).text((5, 4), f'{tag} {k} {t}s {v}', fill=(255, 255, 160)); row.append(np.asarray(i))
    im.append(np.concatenate(row, 1))
Image.fromarray(np.concatenate(im, 0)).save(P / f'review/{o}.png'); print(P / f'review/{o}.png')
