"""Packs the charts of a frozen texture set again with a longer search (sparrow); charts, seams, stretch and density ratios stay. repack.py <Head|Body> <seconds> <runs> -> work/pt/geo_<set>_packed.npz and its cover"""
import subprocess, sys, tempfile
from common import *
w, sec, runs = sys.argv[1], sys.argv[2], sys.argv[3]; q = dict(np.load(F_ / f'geo_{w}.npz')); f, uv = q['f'], q['uv'].astype(float); C = P.parent / 'claude_shared'; par = list(range(len(f))); seen = {}
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i in range(len(f)):
    for k in range(3):
        a, b = (int(f[i, k]), uv[i, k]), (int(f[i, (k + 1) % 3]), uv[i, (k + 1) % 3]); a, b = (a, b) if a[0] < b[0] else (b, a)
        for j, u in seen.setdefault((a[0], b[0]), []):
            if np.abs(u - np.r_[a[1], b[1]]).max() < 1e-5: par[find(i)] = find(j)
        seen[a[0], b[0]].append((i, np.r_[a[1], b[1]]))
isl = np.unique([find(i) for i in range(len(f))], return_inverse=True)[1]; area = lambda u: float(np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0]) * (u[:, 1, 1] - u[:, 0, 1])).sum() / 2)
with tempfile.TemporaryDirectory(dir=P / 'work/tmp') as t:
    np.savez(f'{t}/in.npz', uv=uv, island=isl); r = subprocess.run([str(C / 'sparrow_venv/py/bin/python'), '-I', str(P / 'scripts/sparrow_pack.py'), f'{t}/in.npz', f'{t}/out.npz', '--size', str(SIZE[w]), '--sep', '4' if w == 'Head' else '8', '--seconds', sec, '--runs', runs, '--fill', str(max(.60, area(uv) - .005)), '--sparrow', str(C / 'sparrow_venv/bin/sparrow')], capture_output=True, text=True, cwd=t); print(r.stdout[-1500:], r.stderr[-500:]); n = np.load(f'{t}/out.npz')['uv'].reshape(uv.shape)
print(w, 'islands', isl.max() + 1, 'cover', round(area(uv), 4), '->', round(area(n), 4), 'inside', n.min() >= 0 and n.max() <= 1); q['uv'] = n.astype(q['uv'].dtype); np.savez(OUT / f'geo_{w}_packed.npz', **q)
