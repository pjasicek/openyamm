"""feet.py [clips.npz] [-v clip ...]: what the soles do on the floor, every frame, from the real sole vertices (rig.npz). A foot is down while its lowest sole vertex is under DOWN.
One-shots: per contact the farthest the touching sole vertices get from where they landed, and the path they rub (mm). Gaits: speed of the touching vertices against the ground's
(stride of the binding / length): mean, spread, and how far the foot skates from its place on the ground in one contact. -v prints the frames of a clip. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; DOWN, TOUCH = .010, .008; STRIDE = dict(Walking=1.66, Running=3.2, Sprint=3.2); GAIT_DOWN = dict(Walking=.012, Running=.012, Sprint=.012)
g = np.load(P / 'work/rig.npz'); PT = [str(x) for x in g['parts']]; SOLE = np.isin(g['part'], [i for i, n in enumerate(PT) if n.startswith('Boot') and 'cuff' not in n]); V, W = g['v'][SOLE], g['w'][SOLE]; SIDE = dict(L=V[:, 0] > 0, R=V[:, 0] < 0)
def skin(R, p): A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('njab,jb->nja', A, g['pos']); return np.einsum('vj,njab,vb->nva', W, A, V, optimize=True) + np.einsum('vj,nja->nva', W, t, optimize=True)
def runs(m):
    o, s = [], None
    for i, x in enumerate(list(m) + [False]):
        if x and s is None: s = i
        if not x and s is not None: o.append((s, i - 1)); s = None
    return o
def step(S, f, ground=0.):
    """Mean sideways step of the vertices that touch in frames f and f+1, relative to ground moving at `ground` m/frame along +y."""
    a, b = S[f], S[f + 1]; lo = max(a[:, 2].min(), b[:, 2].min()); k = np.maximum(a[:, 2] - a[:, 2].min(), b[:, 2] - b[:, 2].min()) < TOUCH
    if not k.any(): k = (a[:, 2] + b[:, 2]).argmin()[None]
    return (b[k] - a[k])[:, :2].mean(0) - [0, ground]
def report(c, clips, verbose=(), stride=STRIDE):
    out = {}
    for k in clips:
        S = skin(c[k + '|R'], c[k + '|p']); n = len(S); gait = k in stride; gr = stride[k] / (n - 1) if gait else 0.
        for s, m in SIDE.items():
            X = S[:, m]; z = X[..., 2].min(1); down = z < (GAIT_DOWN[k] if gait else DOWN); E = []; sp = []
            if gait and down.all() is not True and down[0] and down[-1]:      # a contact over the seam of the loop is one contact
                r0 = next(i for i in range(n) if not down[i]); order = [(r0 + i) % (n - 1) for i in range(n - 1)]
            else: order = list(range(n))
            for a, b in runs(down[order]):
                if b == a: continue
                q = np.zeros(2); path = 0; far = 0; steps = []
                for i in range(a, b): f = order[i]; d = step(X, f, gr); q = q + d; path += np.linalg.norm(d); far = max(far, np.linalg.norm(q)); steps.append(np.linalg.norm(d)); sp.append((d[1] + gr) * 30)
                E.append((order[a], order[b], round(far * 1000), round(path * 1000), round(max(steps) * 1000), order[a + int(np.argmax(steps))]))
            out[k, s] = E, sp, gr * 30
            print(f'{k:9s} {s}', 'down %3.0f %%' % (100 * down.mean()), ' '.join(f'[f{a}-{b}: off {far}, path {pa}, worst step {w} at f{x}]' for a, b, far, pa, w, x in E), f'| contact speed {np.mean(sp):.2f} m/s, sd {np.std(sp):.2f}, {np.min(sp):.2f}..{np.max(sp):.2f}, ground {gr * 30:.2f}' if gait and sp else '')
            if k in verbose:
                for f in range(n - 1): d = step(X, f, gr); print(f'   f{f:2d} {s} low {z[f] * 1000:6.1f} mm toe/heel {X[f][V[m][:, 1] < np.percentile(V[m][:, 1], 15), 2].min() * 1000:5.0f}/{X[f][V[m][:, 1] > np.percentile(V[m][:, 1], 85), 2].min() * 1000:5.0f} at {X[f][:, 0].mean():.3f},{X[f][:, 1].mean():.3f} step {d[0] * 1000:6.1f},{d[1] * 1000:6.1f}')
    return out
if __name__ == '__main__':
    a = sys.argv[1:]; v = a[a.index('-v') + 1:] if '-v' in a else []; f = a[0] if a and a[0] != '-v' else P / 'work/clips.npz'; c = np.load(f); names = sorted({x.split('|')[0] for x in c.files})
    report(c, v or [k for k in names if k != 'Dead'], v)
