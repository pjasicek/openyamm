"""Paths of the staff's head and the left palm: a dot per frame on the posed mesh at the blow, front and side, with the speed curves. traj.py <out.png> clip:blow_seconds ... ; prints speed peak and palm direction at the blow."""
import sys; import numpy as np; import fast; from pose import Fig; from PIL import Image, ImageDraw
G = Fig(); rows = []; R = 760; SZ = 2.6; AT = np.array([0, -.25, 1.05]); COL = {'staff head': (255, 90, 70), 'left palm': (90, 190, 255)}
for a in sys.argv[2:]:
    c, bl = a.split(':'); fb = round(float(bl) * 30); T = {'staff head': G.joint(c, 'Socket_Staff_Head'), 'left palm': G.joint(c, 'Socket_LeftPalm')}; row = []; X, F, col, _ = G.at(c, fb); n = G.n(c)
    for az in (0, -90):
        r, u, d = fast.view_axes(az, 0); im = Image.fromarray((fast.draw(X, F, 1 - (1 - col) ** 1.8, az, 0, AT, SZ, R) * 255).astype('u1')); D = ImageDraw.Draw(im); px = lambda P: np.c_[R / 2 + (P - AT) @ r * R / SZ, R / 2 - (P - AT) @ u * R / SZ]
        for k, P in T.items():
            q = px(P); D.line([tuple(x) for x in q], fill=COL[k], width=1)
            for i, (x, y) in enumerate(q): s = 2.5 if i != fb else 7; D.ellipse((x - s, y - s, x + s, y + s), fill=COL[k] if i <= fb else tuple(v // 2 for v in COL[k]), outline=(255, 255, 255) if i == fb else None)
        D.text((8, 8), f'{c} {"front" if az == 0 else "his right side"}: bright dots before the release (f{fb}, {bl} s), dark after', fill=(255, 255, 255)); row.append(np.asarray(im) / 255)
    im = Image.new('RGB', (R, R), (30, 34, 40)); D = ImageDraw.Draw(im); y0 = R - 40; D.text((8, 8), 'speed, m/s; white line = release', fill=(255, 255, 255)); print(f'== {c}, release f{fb}')
    for t in range(0, 11): D.line((30, y0 - t * 60, R - 20, y0 - t * 60), fill=(60, 66, 74)); D.text((8, y0 - t * 60 - 6), str(t), fill=(160, 160, 160))
    for k, P in T.items(): v = np.linalg.norm(np.gradient(P, axis=0), axis=1) * 30; D.line([(30 + i * (R - 50) / (n - 1), y0 - x * 60) for i, x in enumerate(v)], fill=COL[k], width=2); D.text((R - 120, 30 + 16 * list(T).index(k)), k, fill=COL[k]); i = int(v.argmax()); h = G.ix[f'B_{"R" if k[0] == "s" else "L"}_Hand']; RR = G.c[c + '|R'][fb]; print(f'   {k:11s} peak {v.max():.1f} m/s at f{i} ({i / 30:.2f} s); at the release {v[fb]:.1f}; place {P[fb].round(2)}; palm faces {RR[h][:, 2].round(2)}, fingers point {(-RR[h][:, 0]).round(2)} (target is -y)')
    x = 30 + fb * (R - 50) / (n - 1); D.line((x, 40, x, y0), fill=(255, 255, 255)); row.append(np.asarray(im) / 255); rows.append(row)
fast.save(rows, sys.argv[1])
