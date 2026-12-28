from geo import *
d = np.load(P / 'work/base.npz'); b = np.zeros(len(d['co']), bool); b[d['g_body']] = 1; f = [list(dict.fromkeys(q)) for q in d['faces'] if b[q].all()]; v, f = compact(d['co'].astype(float), f); t = tri(f)
print(len(v), len(f)); sheet([view(v, t, az=a, at=(0, 0, .92), size=1.95, res=800, el=0) for a in (0, 90, 180)] + [view(v, t, az=a, at=(0, -.05, 1.70), size=.42, res=800) for a in (0, 90, 35)], 3, P / 'work/film/base.png')
print([n for n in d['tn'] if 'torso' in n or 'stomach' in n or 'neck' in n or 'muscle' in n or 'hand' in n or 'foot' in n])
