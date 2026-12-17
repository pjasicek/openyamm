import numpy as np
from PIL import Image

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'


def red_skin(rgba):
    M = rgba.astype(np.int32)
    r, g, b, a = M[..., 0], M[..., 1], M[..., 2], M[..., 3]
    return (a > 128) & (r > 70) & (r > 1.6 * g) & (r > 1.6 * b)


M = np.asarray(Image.open(f'{HEAD}/02_back.png').convert('RGBA'))
R = np.asarray(Image.open(f'{HEAD}/input_renders/02_back.png').convert('RGBA'))
sm = red_skin(M)
sr = red_skin(R)
print('back view: red-skin columns per row, left ear (x<512) and right ear (x>=512)')
for y in range(580, 720, 10):
    out = []
    for lo, hi in [(280, 512), (512, 740)]:
        cm = np.nonzero(sm[y, lo:hi])[0] + lo
        cr = np.nonzero(sr[y, lo:hi])[0] + lo
        fm = '%d-%d' % (cm.min(), cm.max()) if len(cm) else '-'
        fr = '%d-%d' % (cr.min(), cr.max()) if len(cr) else '-'
        out.append('render %-8s master %-8s' % (fr, fm))
    print(' y %d  L: %s | R: %s' % (y, out[0], out[1]))
print('red-skin px total: render %d master %d' % (sr.sum(), sm.sum()))
# where master red overlaps render near-black hair
hair_r = (R[..., 3] > 128) & (R[..., :3].max(axis=2) < 45)
ov = sm & hair_r
print('master red-skin px on render hair:', int(ov.sum()))
ys, xs = np.nonzero(ov)
if len(xs):
    print('  bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    left = xs < 512
    print('  left ear part', int(left.sum()), 'right ear part', int((~left).sum()))
