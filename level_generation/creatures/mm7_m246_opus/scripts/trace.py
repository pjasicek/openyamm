"""Trajectory of the blade's tip and edge, both hands, on the mesh: trace.py <clip> <blow seconds> -> review/trace_<clip>.png and the speeds."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from PIL import Image, ImageDraw
clip, blow = sys.argv[1], round(float(sys.argv[2]) * 30); c = np.load(P / 'work/clips.npz'); R, p = c[clip + '|R'], c[clip + '|p']; B, S = skin(R, p); tip = S[:, SV[:, 1].argmax()]; rh, lh = p[:, ix['Sword']], p[:, ix['B_L_Hand']]; ed = R[:, ix['Sword']][:, :, 0]; sp = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30; v = np.diff(p[:, ix['Sword']] + R[:, ix['Sword']][:, :, 1] * .75, axis=0); lead = (v * (ed[1:] + ed[:-1]) / 2).sum(1) / (np.linalg.norm(v, axis=1) + 1e-9)
print('tip m/s', sp.round(1).tolist()); print('edge leads (1 = straight)', lead.round(2).tolist()); print('fastest', sp.argmax() + 1, 'blow frame', blow, 'tip at the blow', tip[blow].round(2), 'hand', rh[blow].round(2)); SZ, size = 760, 3.7; out = []
for az in (0, -90, 20):
    el = 60 if az == 20 else 3; at = [0, -.35, 1.05]; im = Image.fromarray((render(B[blow], S[blow], az, el, at, size, SZ) * 255).astype('u1')); d = ImageDraw.Draw(im); z, e = np.radians(az), np.radians(el); dv = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); r = np.array([np.cos(z), np.sin(z), 0]); u = np.cross(r, dv); u = u if u[2] >= 0 else -u; xy = lambda X: (SZ / 2 + (X - at) @ r * SZ / size, SZ / 2 - (X - at) @ u * SZ / size)
    for X, col in ((lh, (110, 200, 255)), (rh, (255, 190, 60)), (tip, (255, 80, 80))):
        a, b = xy(X); d.line(list(zip(a, b)), fill=col, width=1)
        for f in range(len(X)): q = 6 if f == blow else 2.4; d.ellipse([a[f] - q, b[f] - q, a[f] + q, b[f] + q], fill=(255, 255, 255) if f == blow else col); [d.text((a[f] + 5, b[f] - 5), str(f), fill=col) for _ in (0,) if f % 5 == 0 and X is not lh]
    if az == 0: d.text((6, 6), f'{clip}: blade tip red, sword hand orange, left hand blue; one dot per frame (30 fps), white = blow {blow / 30:.2f} s', fill=(255, 255, 200))
    out.append(np.asarray(im))
Image.fromarray(np.concatenate(out, 1)).save(P / f'review/trace_{clip}.png'); print(P / f'review/trace_{clip}.png')
