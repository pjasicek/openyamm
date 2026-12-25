"""trace.py <clips.npz or GLB> [clips|all] [v] [who]: the lead's cloth measure (opus_wave/motion_trace/cloth_motion.py: all points of a part against the bone that carries it, mm per 1/30 s, points that turn back) for cape, loin cloth, cords and tassels of every clip. v: every frame; who: the fastest pieces of the cape and the loin cloth."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; MT = P.parent / 'opus_wave/motion_trace'; sys.path.insert(0, str(MT)); K = 1.70 / 1.663
PARTS = dict(cape=('B_Cape', 'B_Spine1'), loin=('B_Loin', 'B_Pelvis'), cordL=('B_CordL', 'B_L_Thigh'), cordR=('B_CordR', 'B_R_Thigh'), tassel=('B_Tassel', 'Spear')); REF = dict(cape=('B_Spine1',), loin=('B_Pelvis', 'B_L_Calf', 'B_R_Calf'), cordL=('B_L_Calf',), cordR=('B_R_Calf',), tassel=('Spear',))
def fromnpz(f):
    import rt; r = rt.Rig('work/frozen/rig.npz'); d = np.load(f); PT = np.array([str(x) for x in r.g['parts']])[r.g['part']]; dom = np.array(r.NM)[r.W.argmax(1)]; k = 1.70 / float(r.V[:, 2].max())
    for c in sorted({q.split('|')[0] for q in d.files if q.endswith('|R')}): R, p = d[c + '|R'], d[c + '|p']; yield c, r.skin(R, p) * k, dom, PT, lambda b, R=R, p=p: (R[:, r.ix[b]], p[:, r.ix[b]] * k)
def fromglb(f):
    import fk; src = (MT / 'cloth_motion.py').read_text().split("\nreport('")[0]; ns = dict(__file__=str(MT / 'cloth_motion.py')); exec(compile(src, 'cloth_motion', 'exec'), ns); g = fk.G('mm6_natm', str(f))      # the lead's own functions, without the calls for other models at their end
    for a in g.j['animations']:
        t, V, dom, W, idx = ns['skinned'](g, a['name'])
        def at(b, W=W, idx=idx): M = W[b][idx]; return M[:, :3, :3] / np.linalg.norm(M[:, :3, :3], axis=1, keepdims=True), M[:, :3, 3]
        yield a['name'], V, dom, None, at
def measure(V, at, base, ref):
    R, p = at(base); L = np.einsum('nba,nvb->nva', R, V - p[:, None]) * 1000; d = np.diff(L, axis=0); sp = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = np.r_[0, ((dot < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 4)).mean(1) * 100]; q = [np.linalg.norm(np.diff(at(b)[1], axis=0), axis=1) * 1000 for b in ref]; dr = np.einsum('nab,ncb->nac', R[1:], R[:-1]); return sp, rev, np.array(q), np.degrees(np.arccos(np.clip((np.trace(dr, axis1=1, axis2=2) - 1) / 2, -1, 1)))
if __name__ == '__main__':
    a = sys.argv; want = a[2] if len(a) > 2 and a[2] not in ('v', 'who') else 'all'; src = fromglb(a[1]) if a[1].endswith('.glb') else fromnpz(a[1])
    for c, V, dom, PT, at in src:
        if want != 'all' and c not in want.split(','): continue
        for n, (key, base) in PARTS.items():
            s = np.char.startswith(dom.astype(str), key); sp, rev, q, turn = measure(V[:, s], at, base, REF[n]); p95 = np.percentile(sp, 95, axis=1); i, j, m = p95.argmax(), rev.argmax(), sp.max(1).argmax(); T = lambda k: f'{(k + 1) / 30:.3f}'
            print(f'{c:9s}{n:7s} 95 % {p95[i]:4.0f} mm at {T(i)} ({"/".join(REF[n])} {"/".join(f"{x:.0f}" for x in q[:, i])}) | max {sp.max():4.0f} at {T(m)} | median most {np.median(sp, axis=1).max():3.0f} | turning back {rev[j]:3.0f} % at {T(j)}, frames over 10 %: {int((rev > 10).sum())}')
            if 'v' in a: print('\n'.join(f'    {T(k)} median {np.median(sp[k]):4.0f} 95% {p95[k]:4.0f} max {sp[k].max():4.0f} back {rev[k]:3.0f} % | ' + ' '.join(f'{x:.0f}' for x in q[:, k]) + f' | bone turns {turn[k]:.0f}' for k in range(len(sp))))
            if 'who' in a and n in ('cape', 'loin') and PT is not None:
                import collections; k = p95.argsort()[::-1][:3]; ii = np.nonzero(s)[0]
                for f in k: h = ii[sp[f] >= np.percentile(sp[f], 95)]; print('    who', T(f), collections.Counter((PT[x], dom[x]) for x in h).most_common(9))
