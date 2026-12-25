"""collapse.py LODW=<folder> LEVEL=n,n,... ...: collapses the named levels once and keeps every face count of the list (tris_<n>); lods.py picks one with LODSET. Then the faces per part of each count."""
import sys, os, subprocess, numpy as np
import lods as L
from lods import *
def run(jobs):
    no = np.zeros(len(F), bool); ps = []
    d0 = skeleton_glb(); d0.d['meshes'][0]['primitives'] = [d0.prim(V, F[m], N[m], UV[m], 0, WT) for m in (~HEADF, HEADF)]; d0.write(W / 'near.glb'); d1 = skeleton_glb(); d1.d['meshes'][0]['primitives'] = [d1.prim(sunk(), F, N, UV, 0, WT)]; d1.write(W / 'one.glb')
    for k, n in jobs.items():
        np.savez(W / f'{k}_w.npz', w=weights(k), lock=no, drop=is_(*LV[k][1]) | (LINING if k in ('LOD2', 'LOD3') else no), free=no)
        ps.append(subprocess.Popen([VPY, '-W', 'ignore', '-B', P / 'scripts/qem.py', W / ('near.glb' if k == 'LOD1' else 'one.glb'), 'Soldier', W / f'{k}.npz', n, '--weights', W / f'{k}_w.npz', *OPT[k]], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'}, stdout=open(W / f'{k}.log', 'w'), stderr=subprocess.STDOUT))
    assert not any([p.wait() for p in ps])
def table(folder, keys):
    o = {}
    for k in keys:
        q = np.load(folder / f'{k}.npz')
        for t in [x for x in q.files if x.startswith('tris_')]:
            T = q[t]; s = T[:, 4] + np.where(T[:, 0] == 1, int((~HEADF).sum()), 0) if k in ('LOD0', 'LOD1') else T[:, 4]; o[f'{k}:{t[5:]}'] = np.bincount(PT[s], minlength=len(PN))
    return o
if __name__ == '__main__':
    jobs = dict(a.split('=') for a in sys.argv[1:] if '=' in a and not a.startswith('LODW')); run(jobs) if jobs else None
    a = table(P / 'work/lod', list(LV)); b = table(W, list(jobs) or list(LV)); c = {'LOD0': np.bincount(PT, minlength=len(PN)), **{'old ' + k: v for k, v in a.items() if not jobs or k.split(':')[0] in jobs}, **b}
    print('%-10s' % 'part', *['%13s' % k for k in c]); [print('%-10s' % n, *['%13d' % v[i] for v in c.values()]) for i, n in enumerate(PN)]
