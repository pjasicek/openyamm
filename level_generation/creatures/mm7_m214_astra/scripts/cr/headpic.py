"""Colours for grey head pictures (a face without iris and brow cannot be judged) and the eyeballs."""
from mh import *; import json
ID = json.loads((P / 'scripts/cr/face_ids.json').read_text())
def eyes(eye, rad, aim=(-.03, -1, -.045), iris=.0062, pupil=.0026):
    vs, fs, cs, n = [], [], [], 0
    for k in (1, -1):
        e = eye * [k, 1, 1]; f = unit(np.array(aim) * [k, 1, 1]); x = unit(np.cross([0, 0, 1], f)); z = np.cross(f, x); R = [0, pupil, iris * .86, iris, .0095, .0125]; G = [(.02, .02, .02), (.20, .17, .13), (.07, .06, .05), (.62, .61, .60), (.55, .54, .53)]; a = np.linspace(0, 2 * np.pi, 33)[:-1]; rows = []
        for r in R: th = np.arcsin(min(r / rad, 1)); rows.append(e + rad * (np.cos(th) * f + np.sin(th) * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * z)))
        v = np.vstack(rows)
        for i in range(5):
            for j in range(32): q = [i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j]; fs += [[n + q[0], n + q[1], n + q[2]], [n + q[0], n + q[2], n + q[3]]]; cs += [G[i]] * 2
        vs.append(v); n += len(v)
    v, f = np.vstack(vs), np.array(fs); m = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); w = v[f].mean(1) - np.where(v[f].mean(1)[:, :1] > 0, eye[None], eye[None] * [-1, 1, 1]); fl = (m * w).sum(1) < 0; f[fl] = f[fl][:, ::-1]; return v, f, np.array(cs)
def colours(v, f, B, eye, skin=(.47, .435, .41)):
    c = v[f].mean(1) * [1, 1, 1]; a = np.abs(c[:, 0]); z = c[:, 2] - eye[2]; col = np.tile(skin, (len(f), 1)); fr = c[:, 1] < -.05
    bx, bz = [.0095, .020, .031, .042, .050], [.0125, .0165, .0190, .0185, .0140]; bw = [.0030, .0030, .0026, .0019, .0008]; w = fr * (a > .0085) * (a < .051) * (np.abs(z - np.interp(a, bx, bz)) < np.interp(a, bx, bw)); col = np.where(w[:, None] > 0, [.13, .11, .10], col)
    lp = B[np.array(ID['LIP'][4])]; pts = np.vstack([lp, lp * [-1, 1, 1]]); ce = pts.mean(0); an = lambda p: np.arctan2(p[:, 2] - ce[2], p[:, 0]); o = np.argsort(an(pts)); R = np.hypot(pts[o, 0], pts[o, 2] - ce[2]); q = np.interp(an(c), an(pts)[o], R, period=2 * np.pi); lip = fr & (np.hypot(c[:, 0], c[:, 2] - ce[2]) < q) & (np.abs(c[:, 2] - ce[2]) < .02); return np.where(lip[:, None], [.36, .27, .25], col)
