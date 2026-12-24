"""Outline of the finished face against the master's (half widths, working pixels) and the jaw correction for face.json -> scripts/face_jaw.json. Repeat with head.py until the numbers agree."""
from geo import *
S = json.loads((P / 'scripts/face.json').read_text()); v = Mesh.load(P / 'work/head.npz').p['Skin'][0]; k = S['k']; tip = v[np.abs(v[:, 0]) < .001][:, 1].min(); J = np.array(S['jaw'], float); out = []
W_ = {592: 208, 616: 205, 640: 200, 664: 192, 688: 181, 712: 161, 730: 142, 748: 117, 764: 90}
for y, hw in W_.items():
    z = S['z0'] - (y - 556) * k; m = (np.abs(v[:, 2] - z) < .002) & (v[:, 1] - tip < .098); c = v[m, 0].max() / k; a = 1 - (1 - np.interp(y, *J.T)) * (hw + 1) / c; out.append([y, float(a)]); print(y, 'target', hw, 'now', round(c, 1), 'jaw', round(a, 3))
o = np.array(out); c = np.polyfit((o[:, 0] - 680) / 80, o[:, 1], 2); y = np.array([600, 640, 680, 720, 760]); a = np.clip(np.polyval(c, (y - 680) / 80), 0, .16)       # one smooth curve, no ripples
(P / 'scripts/face_jaw.json').write_text(json.dumps([[500, 0], [560, round(float(a[0]) * .7, 4)]] + [[int(q), round(float(w), 4)] for q, w in zip(y, a)] + [[810, round(float(a[-1]) * .8, 4)], [870, 0]]))
