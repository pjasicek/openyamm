"""LOD0 from the decimated skin and vest and the gear made at game resolution -> work/c/M440.npz (vb, n, f, j, w, parts, mat). assemble.py imp | low <skin count> <vest count>"""
import sys
from gear import *
F = P / 'work/c/pieces.npz'
def corner_normals(v, f, limit=48.):
    """normals with hard edges where faces meet at more than limit degrees: vertices are split there"""
    fn = fnormals(v, f); u = unit(fn); L = v.round(3); _, k = np.unique(L, axis=0, return_inverse=True); k = k.ravel(); own = [[] for _ in range(k.max() + 1)]
    for i, t in enumerate(f):
        for q in t: own[k[q]].append(i)
    c = np.cos(np.radians(limit)); nv, idx, seen = [], np.zeros_like(f), {}
    for i, t in enumerate(f):
        for j, q in enumerate(t):
            o = np.array(own[k[q]]); m = unit(fn[o[u[o] @ u[i] > c]].sum(0)); key = (q, *np.round(m, 2)); 
            if key not in seen: seen[key] = len(nv); nv.append((q, m))
            idx[i, j] = seen[key]
    return np.array([q for q, _ in nv]), np.array([m for _, m in nv]), idx
if sys.argv[1] == 'imp':
    d = dict(np.load(F)); v = d['skin_vb']; pt = d['skin_parts'].astype(str); x, y, z = v.T; near = lambda y0, w: np.exp(-((y - y0) / w) ** 2); digit = np.char.startswith(pt, 'Digit') | np.char.startswith(pt, 'Palm'); foot = np.char.startswith(pt, 'Foot') | np.char.startswith(pt, 'Toes')
    imp = np.full(len(v), .32); imp[digit] = .74; imp[foot] = .42; fc = pt == 'Face'; imp[fc] = .32; front = fc & (z > 300) & (y < 1425); imp[front] = .84; i = np.nonzero(np.char.startswith(pt, 'Toes'))[0]; imp[i] = .5; ear = fc & (abs(x) > 96) & (y > 1290) & (y < 1400) & (z > 175) & (z < 290); print('ear points', ear.sum()); imp[ear] = .965; imp[np.char.startswith(pt, 'Digit')] = .80; thigh = np.char.startswith(pt, 'Leg') & (y > 420); imp[thigh] = .2
    d['skin_imp'] = np.clip(imp, 0, 1); d['skin_fac'] = 5.; np.savez(F, **d); print('weights written')
else:
    d = dict(np.load(F)); l = np.load(P / 'work/c/low.npz'); ns, nv = sys.argv[2:4]; out = []
    for name, n in (('skin', ns), ('vest', nv)):
        v, f = l[f'{name}_{n}_v'], l[f'{name}_{n}_f']; sv, sf, sW = d[name + '_vb'], d[name + '_f'], d[name + '_W']; dn, i = cKDTree(sv).query(v, 24); face = np.einsum('ijk,ik->ij', vnormals(sv, sf)[i], vnormals(v, f)); q = np.maximum(np.clip(face, 0, 1) ** 2, 1e-5) / np.maximum(dn, .5) ** 4;      # never from the skin that faces it: touching thighs and fingers would share their weights
        q /= q.sum(1, keepdims=True); W = np.einsum('ij,ijk->ik', q, sW[i]); n0 = SN if name == 'skin' else vnormals(sv, sf)
        if name == 'skin': m = unit(np.einsum('ij,ijk->ik', q, vnormals(sv, sf)[i])); own = vnormals(v, f); g_ = np.clip(((m * own).sum(1) - .35) / .4, 0, 1)[:, None]; m = unit(m * g_ + own * (1 - g_)); j, w = pack(W); out.append(dict(vb=v, n=m, f=f, j=j, w=w, parts=d['skin_parts'][i[:, 0]], mat=d['skin_mat'][cKDTree(sv[sf].mean(1)).query(v[f].mean(1))[1]]))
        else: o, m, f = corner_normals(v, f, 55); j, w = pack(W); out.append(dict(vb=v[o], n=m, f=f, j=j[o], w=w[o], parts=np.full(len(o), 'Vest', dtype='U24'), mat=np.full(len(f), 'Strap', dtype='U12')))
    g_ = {k: d['gear_' + k] for k in ('vb', 'f', 'j', 'w', 'parts', 'mat')}; o, m, f = corner_normals(g_['vb'], g_['f']); out.append(dict(vb=g_['vb'][o], n=m, f=f, j=g_['j'][o], w=g_['w'][o], parts=g_['parts'][o], mat=g_['mat']))
    r = {k: [] for k in out[0]}; b = 0
    for q in out:
        for k in r: r[k].append(q[k] + b if k == 'f' else q[k])
        b += len(q['vb'])
    r = {k: np.concatenate(x) for k, x in r.items()}; a = fnormals(r['vb'], r['f']); ok = np.linalg.norm(a, axis=1) > 1e-3; r['f'], r['mat'] = r['f'][ok], r['mat'][ok]; r['w'] = r['w'] / r['w'].sum(1, keepdims=True)
    np.savez(P / 'work/c/M440.npz', **r); print('triangles', len(r['f']), 'vertices', len(r['vb'])); pt = r['parts'][r['f'][:, 0]]; [print('  %-12s %d' % (k, (pt == k).sum())) for k in ('Face', 'Nape', 'Barrel', 'ArmL', 'LegL', 'PalmL', 'DigitR0', 'DigitR1', 'DigitL1', 'FootL', 'ToesL', 'Vest')]
