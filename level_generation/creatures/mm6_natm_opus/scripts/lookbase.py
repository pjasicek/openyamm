from geo import *
d = np.load(P / 'work/base.npz'); co = d['co'].astype(float); b = np.zeros(len(co), bool); b[d['g_body']] = 1; F = [list(dict.fromkeys(q)) for q in d['faces'] if b[q].all()]; v, f = compact(co, F); v, f = cc(v, f, 1); f = tri(np.asarray(f)); h = v[:, 2].max(); print(v.min(0), v.max(0), [str(x) for x in d['tn']])
m = v.copy()
sheet([view(v, f, (.62, .6, .57), a, 0, (0, 0, h / 2), h * 1.06, 1000, wh=.75) for a in (0, 35, 90, 180)], 4, P / 'work/tmp/base.png')
