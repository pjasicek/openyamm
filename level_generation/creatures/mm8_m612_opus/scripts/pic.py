"""pic.py <high|game|npz name> <set> ...: standard clay pictures of a mesh in work/ into work/tmp/<name>_<set>.png"""
from geo import *; import sys
SETS = {'body': ((0, .05, .90), 1.92, 1000, [(0, 0), (35, 5), (90, 0), (180, 0)], 0), 'head': ((0, -.06, 1.60), .50, 900, [(0, 0), (40, 5), (90, 0), (180, 0), (-140, 10), (0, 60)], 1.2), 'face': ((0, -.15, 1.53), .27, 1000, [(0, 0), (35, -5), (90, 0)], 1.), 'hand': ('wrist', .34, 800, [(90, 0), (-90, 0), (0, 0), (180, 0)], 0), 'foot': ('foot', .46, 800, [(0, 5), (90, 0), (-90, 0), (150, 20)], 0), 'back': ((0, .05, 1.2), .8, 1000, [(180, 0), (125, 10), (90, 0)], 0)}
if __name__ == '__main__':
    m = Mesh.load(P / f'work/{sys.argv[1]}.npz'); v, f, c = m.tris(); d = np.load(P / 'work/skin.npz'); J = dict(zip([str(x) for x in d['bn']], d['J']))
    for s in sys.argv[2:]:
        at, size, res, vs, pe = SETS[s]; at = at if not isinstance(at, str) else J['wrist.L'] + [.03, -.02, -.10] if at == 'wrist' else J['foot.L'] * [1, 1, 0] + [.02, -.06, .13]; k = np.linalg.norm(v[f].mean(1) - at, axis=1) < size * (1.1 if s != 'body' else 2); k &= (v[f][:, :, 0].mean(1) > .30) if s == 'hand' else (v[f][:, :, 0].mean(1) > 0) if s == 'foot' else True; sheet([view(v, f[k], c[k], a, e, at, size, res, persp=pe) for a, e in vs], 3 if len(vs) in (3, 6) else 4, P / f'work/tmp/{sys.argv[1]}_{s}.png')
