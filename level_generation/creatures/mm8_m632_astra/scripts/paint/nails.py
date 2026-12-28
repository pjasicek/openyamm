"""The sprite's rows of small dull studs on the belt, which the mesh does not have: nails.py -> work/uv2/nails.json (centres in metres on the belt's face) and small discs drawn into work/repaint/belt_<view>.png,
so that the picture model paints the same nail at the same place in every view. Run after views.py belt."""
import json, shutil
import numpy as np
from PIL import Image, ImageDraw
import geo, sets
P = geo.P; q = geo.load('Body'); k = np.flatnonzero(q['part'] == 'Belt'); T = q['v'][q['f'][k]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; mid = T.mean((0, 1)); c = T.reshape(-1, 3); print('belt z', c[:, 2].min(), c[:, 2].max(), 'x', c[:, 0].min(), c[:, 0].max(), 'y', c[:, 1].min(), c[:, 1].max(), 'faces', len(k))
R = .0075; STEP = .052
def hit(o, d):
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); s = o - T[:, 0]; w = np.where(np.abs(a) < 1e-12, 1, a); u = (s * h).sum(1) / w; g = np.cross(s, e1); v = (g @ d) / w; t = (e2 * g).sum(1) / w; m = (np.abs(a) > 1e-12) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0); i = np.flatnonzero(m); return None if not len(i) else (lambda j: (o + d * t[j], n[j] * np.sign(n[j] @ d)))(i[np.argmax(t[i])])
o0 = np.array([mid[0], mid[1], 0]); prof = [(z, h) for z in np.arange(c[:, 2].min(), c[:, 2].max(), .004) if (h := hit(o0 + [0, 0, z], np.array([.6, -.8, 0]))) is not None and abs(h[1][2]) < .55]; z0, z1 = prof[0][0], prof[-1][0]; print('face from', z0, 'to', z1)
big = q['v'][np.unique(q['f'][q['part'] == 'BeltStud'])]; ring = q['v'][np.unique(q['f'][np.isin(q['part'], ('Ring', 'Buckle', 'Pin'))])]; rc = (ring.min(0) + ring.max(0)) / 2; rr = np.ptp(ring[:, 0]) / 2; print('ring', rc, rr); out = []
for row, z in enumerate((z0 + .19 * (z1 - z0), z0 + .81 * (z1 - z0))):
    a = np.linspace(0, 2 * np.pi, 1441); p = np.array([hit(o0 + [0, 0, z], np.array([np.sin(x), -np.cos(x), 0]))[0] for x in a]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; N = round(s[-1] / STEP)
    for i in range(N):
        x = np.interp((i + .5) * s[-1] / N, s, a); h, m = hit(o0 + [0, 0, z], np.array([np.sin(x), -np.cos(x), 0]))
        if h[1] < mid[1] and np.hypot(h[0] - rc[0], h[2] - rc[2]) < rr + R + .004: continue
        if np.linalg.norm(big - h, axis=1).min() < R + .010: continue
        out.append((h, m))
json.dump(dict(r=R, at=[h.round(5).tolist() for h, _ in out]), open(geo.U / 'nails.json', 'w')); print(len(out), 'nails')
L, size = sets.layout('belt', q); S = 1254
for view, A in L.items():
    f = P / f'work/repaint/belt_{view}.png'; b = P / f'work/repaint/plain_belt_{view}.png'; b.exists() or shutil.copy2(f, b); im = Image.open(b).convert('RGB'); K = 4; big_ = im.resize((S * K, S * K), Image.LANCZOS); D = ImageDraw.Draw(big_); d, r, u = A['d'], A['r'], A['u']; co, oo = np.array(A['c'])[0], np.array(A['o'])[0]
    for h, m in out:
        if m @ d < .2: continue
        e1 = np.cross(m, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(m, e1); th = np.linspace(0, 2 * np.pi, 40)
        for rad, col in ((1.25, (38, 28, 24)), (1., (120, 98, 66)), (.55, (150, 126, 88))):
            w = h + R * rad * (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2); xy = np.c_[(.5 + ((w - co) @ r + oo[0]) / size) * S * K, (.5 - ((w - co) @ u + oo[1]) / size) * S * K]; D.polygon([tuple(x) for x in xy], fill=col)
    big_.resize((S, S), Image.LANCZOS).save(f)
