from geo import *
d = np.load(P / 'work/old/old.npz'); T = Tree(d['v'], d['f']); b = np.load(P / 'work/base.npz'); co = b['co'].astype(float); m = np.zeros(len(co), bool); m[b['g_body']] = 1; v, f = compact(co, [list(dict.fromkeys(q)) for q in b['faces'] if m[q].all()]); T2 = Tree(v, tri(f))
def pr(T, xs, z): return [[int(round(1e3 * float(q))) if np.isfinite(q) else None for q in -1. + T.ray(np.c_[np.full(len(z), x), np.full(len(z), -1.), z], (0, 1, 0), 3)[0]] for x in xs]
z = np.arange(1.70, 1.44, -.005); r = pr(T, (.002, .030, -.026, .05), z); print('old: z, y at x=mid, 30, -26, 50')
print(' '.join(f'{int(round(a*1e3))}:{p}/{q}/{s}/{t}' for a, p, q, s, t in zip(z, *r)))
z = np.arange(1.92, 1.66, -.005); r = pr(T2, (.0005, .033, .055), z); print('mpfb'); print(' '.join(f'{int(round(a*1e3))}:{p}/{q}/{s}' for a, p, q, s in zip(z, *r)))
