"""Clip pictures on the real mesh without Blender: strip.py <out.png> <spec> ... cols= res= ; spec = clip:time:azimuth/elevation:x,y,z:size, x,y,z may be a joint
name (camera follows it). part= only these parts. Uses clay.py's shading through a posed copy of the rig mesh."""
import sys, subprocess, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = dict(np.load(P / 'work/clips.npz')); NM = [str(x) for x in g['names']]; BR, Bp = g['R'], g['pos']; a = sys.argv[1:]; out = a[0]; kw = dict(x.split('=', 1) for x in a[1:] if '=' in x); specs = [x for x in a[1:] if '=' not in x]
from PIL import Image
PN = [str(x) for x in g['parts']]; F, part, V, W = g['f'], g['part'], g['v'], g['w']; tmp = P / 'work/tmp'; tmp.mkdir(exist_ok=True)
def one(i, s):
    clip, t, view, at, size = s.split(':'); f = min(round(float(t) * 30), len(c[clip + '|R']) - 1); R, p = c[clip + '|R'][f], c[clip + '|p'][f]; A = R @ BR.transpose(0, 2, 1); q = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, Bp)); d = {}; ns = []
    for k, n in enumerate(PN):
        if 'part' in kw and not n.startswith(tuple(kw['part'].split(','))): continue
        m = part[F[:, 0]] == k; ns.append(n.replace('.L', '.l').replace('.R', '.r')); d[ns[-1] + '_v'], d[ns[-1] + '_f'] = q, np.c_[F[m], -np.ones(m.sum(), int)]
    if at in NM: at = ','.join(f'{x:.4f}' for x in p[NM.index(at)])
    fl = f'tmp/{Path(out).stem}_{i}'; np.savez(P / f'work/{fl}.npz', names=np.array(ns), **d); subprocess.run([sys.executable, str(P / 'scripts/clay.py'), str(P / f'work/{fl}.png'), fl + '.npz', f'views={view}', f'at={at}', f'size={size}', f'res={kw.get("res", 420)}'], check=True, stdout=subprocess.DEVNULL); (P / f'work/{fl}.npz').unlink(); im = Image.open(P / f'work/{fl}.png').convert('RGB'); (P / f'work/{fl}.png').unlink(); return np.array(im)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex: ims = list(ex.map(lambda x: one(*x), enumerate(specs)))
n = int(kw.get('cols', 6)); ims += [np.zeros_like(ims[0])] * (-len(ims) % n); Image.fromarray(np.concatenate([np.concatenate(ims[i:i + n], 1) for i in range(0, len(ims), n)], 0)).save(out); print('STRIP', out)
