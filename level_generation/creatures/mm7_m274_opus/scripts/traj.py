"""Trajectory of the staff's tip and butt and both hands: a dot per frame on the posed mesh at the blow, front and side, with the speed curve under it.
traj.py <out.png> clip:blow_seconds ... . Prints speed peak, reversals before the blow and where the hand or the head points."""
import sys; import numpy as np; import fast; from pose import Fig; from PIL import Image, ImageDraw
G = Fig(); out = sys.argv[1]; rows = []; R = 760; SZ = 3.1; AT = np.array([0, -.2, 1.25]); TIP = np.array([0, .885, 0]); COL = {'staff head': (255, 70, 60), 'staff hand': (255, 210, 60), 'free hand': (90, 200, 255)}
def path(c): R_, p = G.c[c + '|R'], G.c[c + '|p']; j = G.ix['Staff']; f = G.ix['B_R_Finger31']; return {'staff head': p[:, j] + R_[:, j] @ TIP, 'staff hand': p[:, j], 'free hand': p[:, f]}
for a in sys.argv[2:]:
    c, bl = a.split(':'); fb = round(float(bl) * 30); T = path(c); row = []; X, F, col, _ = G.at(c, fb)
    for az in (0, 90):
        r, u, d = fast.view_axes(az, 0); im = Image.fromarray((fast.draw(X, F, col * .75, az, 0, AT, SZ, R) * 255).astype('u1')); D = ImageDraw.Draw(im); px = lambda P: np.c_[R / 2 + (P - AT) @ r * R / SZ, R / 2 - (P - AT) @ u * R / SZ]
        for k, P in T.items():
            q = px(P); D.line([tuple(x) for x in q], fill=COL[k], width=1)
            for i, (x, y) in enumerate(q): s = 2.5 if i != fb else 7; D.ellipse((x - s, y - s, x + s, y + s), fill=COL[k] if i <= fb else tuple(v // 2 for v in COL[k]), outline=(255, 255, 255) if i == fb else None)
        D.text((8, 8), f'{c} {"front" if az == 0 else "his left side"}: bright dots before the blow (f{fb}, {bl} s), dark after', fill=(255, 255, 255)); row.append(np.asarray(im) / 255)
    im = Image.new('RGB', (R, R), (30, 34, 40)); D = ImageDraw.Draw(im); n = G.n(c); y0 = R - 40; D.text((8, 8), 'speed, m/s; white line = blow', fill=(255, 255, 255)); print(f'== {c}, blow f{fb}')
    for k, P in T.items():
        v = np.linalg.norm(np.gradient(P, axis=0), axis=1) * 30; pts = [(30 + i * (R - 50) / (n - 1), y0 - x * 55) for i, x in enumerate(v)]; D.line(pts, fill=COL[k], width=2); D.text((R - 120, 30 + 16 * list(T).index(k)), k, fill=COL[k]); i = int(v.argmax()); w = P[max(0, fb - 10):fb + 1]; dv = np.diff(w, axis=0); L = np.linalg.norm(dv, axis=1); cs = (dv[1:] * dv[:-1]).sum(1) / np.maximum(L[1:] * L[:-1], 1e-9); turn = np.degrees(np.arccos(np.clip(cs, -1, 1)))[(L[1:] > .012) & (L[:-1] > .012)]; print(f'   {k:11s} peak {v.max():.1f} m/s at f{i}; at the blow {v[fb]:.1f}; sharpest turn in the 10 frames before {turn.max() if len(turn) else 0:.0f} deg; place at the blow {P[fb].round(2)}')
    for t in range(0, 9): D.line((30, y0 - t * 55, R - 20, y0 - t * 55), fill=(60, 66, 74)); D.text((8, y0 - t * 55 - 6), str(t), fill=(160, 160, 160))
    x = 30 + fb * (R - 50) / (n - 1); D.line((x, 40, x, y0), fill=(255, 255, 255)); row.append(np.asarray(im) / 255); h = G.ix['B_R_Hand']; RR = G.c[c + '|R'][fb]; print('   free palm faces', (RR[h] @ [0, 0, 1]).round(2), 'fingers point', (-RR[h][:, 0]).round(2), 'staff head points', RR[G.ix['Staff']][:, 1].round(2), '(target is -y)'); rows.append(row)
fast.save(rows, out)
