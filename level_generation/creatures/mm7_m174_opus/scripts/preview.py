"""Solved cloth before it has joints: preview.py <out.png> "clip:view:frames[:size]" ... draws body parts by their joints and the cloth points as solved."""
import sys; import numpy as np; import sim, fast
from PIL import Image, ImageDraw
A = {'front': (0, 0), 'tq': (-40, 0), 'tqr': (40, 0), 'left': (90, 0), 'right': (-90, 0), 'back': (180, 0), 'btq': (140, 0), 'btr': (-140, 0), 'top': (0, 80), 'low': (0, -25), 'high': (30, 40)}; V, W, F = sim.V, sim.W, sim.F; gone = []; opt = dict(a.split('=') for a in sys.argv[2:] if '=' in a); R_ = int(opt.get('res', 300)); rows = []
loc = -np.ones(len(V), int); loc[sim.ALL] = np.arange(len(sim.ALL)); fo = loc[sim.foll]; cl = (fo >= 0); mn = np.array([str(x) for x in sim.B['mats']])[sim.B['mat']]; keep = ~np.isin(sim.fp, gone); col = np.clip(sim.B['col'], 0, 1)
def mesh(c, f):
    X = sim.lbs(V, W, sim.CL[c + '|R'][f:f + 1], sim.CL[c + '|p'][f:f + 1])[0].astype(float); Y = np.load(sim.P / f'work/{__import__("os").environ.get("CLOTH", ".")}/cloth_{c}.npy')[f]; X[cl] = Y[fo[cl]]
    inner = cl & (sim.foll != np.arange(len(V))); N = fast.vnormals(X, F[~np.isin(sim.fp, gone) & ~np.isin(mn, ('lining',))]); X[inner] -= N[sim.foll[inner]] * np.where(np.char.startswith(sim.part[inner].astype(str), 'Front'), .003, .0045)[:, None]; L_ = np.flatnonzero(sim.part == 'SkirtIn'); X[L_[-1]] = X[L_[:sim.nu]].mean(0) + [0, 0, .09]; return X
if __name__ == '__main__':
    for a in [x for x in sys.argv[2:] if '=' not in x]:
        q = a.split(':'); n = len(sim.CL[q[0] + '|R']); fr = [int(x) for x in q[2].split(',')] if ',' in q[2] else np.unique(np.linspace(0, n - 1, int(q[2])).round().astype(int)); s = float(q[3]) if len(q) > 3 else 2.1; at = [float(x) for x in q[4].split(',')] if len(q) > 4 else [0, -.05, .95]; row = []
        for f in fr: X = mesh(q[0], f); im = Image.fromarray((fast.draw(X, F[keep], 1 - (1 - col[keep]) ** 1.4, *A[q[1]], at, s, R_) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'{q[0]} {q[1]} f{f}', fill=(255, 255, 255)); row.append(np.asarray(im) / 255)
        rows.append(row)
    fast.save(rows, sys.argv[1])
