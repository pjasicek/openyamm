"""traj.py out.png: the blow on the mesh, front and side, with the paths of the scissors tip, right hand and left hand; every dot is a frame (30 fps), red = fast; below: tip speed and wrist angle"""
from mot import *
import sys
from PIL import Image, ImageDraw
d = np.load(P / 'work/clips.npz'); R, p = d['Attack|R'], d['Attack|p']; a = np.load(P / 'work/attack.npz'); t = a['t']; hold = a['hold']; j = ix['Scissors']; tip = p[:, j] - R[:, j][:, :, 2] * .138; RH = p[:, ix['B_R_Hand']] + R[:, ix['B_R_Hand']][:, :, 0] * 0; LH = p[:, ix['B_L_Hand']]; S_, res, C = 2.3, 900, (0, -.25, .95); o = []; blow = 24; v = np.r_[0, np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30]
for az in (0, 90):
    X = skin(R[blow:blow + 1], p[blow:blow + 1])[0]; im = Image.fromarray((np.clip(view(X, F_, g['col'], az, 0, C, S_, res), 0, 1) * 255).astype('u1')); D_ = ImageDraw.Draw(im); q = math.radians(az); rt = np.array([math.cos(q), math.sin(q), 0]); px = lambda P_: np.c_[res / 2 + (P_ - C) @ rt / S_ * res, res / 2 - (P_ - C)[:, 2] / S_ * res]
    for path, col in ((LH, (90, 200, 120)), (RH, (240, 200, 70)), (tip, None)):
        k = np.where(hold > .5)[0] if col is None else np.arange(len(t)); Q = px(path)
        for f in k[1:]: c = col or tuple(int(x) for x in (np.array([110, 170, 255]) * (1 - min(v[f] / v.max(), 1)) + np.array([255, 40, 30]) * min(v[f] / v.max(), 1))); D_.line([tuple(Q[f - 1]), tuple(Q[f])], fill=c, width=3)
        for f in k: r = 5 if f == blow else 2.5; D_.ellipse([Q[f, 0] - r, Q[f, 1] - r, Q[f, 0] + r, Q[f, 1] + r], fill=(255, 255, 255) if f == blow else (230, 230, 230))
        if col is None:
            for f in k[::4]: D_.text((Q[f, 0] + 6, Q[f, 1] - 6), str(f), fill=(255, 255, 255))
    o.append(im)
W_ = Image.new('RGB', (res * 2, res + 220), (25, 27, 32)); W_.paste(o[0], (0, 0)); W_.paste(o[1], (res, 0)); D_ = ImageDraw.Draw(W_); x = lambda f: 60 + f * (2 * res - 120) / (len(t) - 1)
for y, m, c, n in ((v, 10, (255, 90, 70), 'tip speed, full height 10 m/s'), (a['wrist'], 45, (240, 200, 70), 'wrist angle, full height 45 degrees')): D_.line([(x(f), res + 200 - 180 * min(y[f] / m, 1)) for f in range(len(t))], fill=c, width=3); D_.text((70 if m == 10 else 420, res + 6), n, fill=c)
for f in range(0, len(t), 4): D_.text((x(f) - 5, res + 204), str(f), fill=(200, 200, 200))
D_.line([(x(blow), res), (x(blow), res + 200)], fill=(255, 255, 255)); D_.text((x(blow) + 5, res + 6), f'blow {t[blow]:.2f} s', fill=(255, 255, 255)); W_.save(sys.argv[1])
