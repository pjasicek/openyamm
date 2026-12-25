from geo import *
import sys
from rast import portrait
m = Mesh.load(P / 'work/skin.npz'); v2, f2, _ = m.p['Skin']; f2 = tri(f2); o = np.load(P / 'work/old/old.npz')
w = sys.argv[1] if len(sys.argv) > 1 else 'body'
if w == 'body': sheet([view(v2, f2, (.62, .6, .57), a, 0, (0, 0, .87), 1.78, 1100, wh=.7) for a in (0, 35, 90, 180)], 4, P / 'work/tmp/body.png')
if w == 'head':
    from headfit import old_frame; V = [v2]; Fs = [f2]; C = [np.tile([.62, .6, .57], (len(f2), 1))]; n = len(v2)
    for s in 'LR': e, ef, c = m.p['Eye.' + s]; ef = tri(ef); V.append(e); Fs.append(ef + n); n += len(e); q = np.tile([.9, .9, .9], (len(ef), 1)); r_ = np.hypot(*(e[ef].mean(1) - (e.min(0) + e.max(0)) / 2)[:, [0, 2]].T); q[(r_ < .0056)] = (.15, .1, .08); C.append(q)
    V, Fs, C = map(np.vstack, (V, Fs, C)); ov = old_frame(o['v']); A = ((0, 0), (38, 0), (90, 0), (180, 0)); at = (0, -.0, 1.565); sheet([portrait(ov, o['f'], np.tile([.62, .6, .57], (len(o['f']), 1)), a, e, at, .32, 640) for a, e in A] + [portrait(V, Fs, C, a, e, at, .32, 640) for a, e in A], 4, P / 'work/tmp/headcmp.png')
