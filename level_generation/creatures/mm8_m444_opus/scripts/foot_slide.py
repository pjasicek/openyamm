"""foot_slide.py: how far each planted boot moves over the ground in Walking, Running and Sprint at the binding strides (metres per loop), and the jump at the loop's end. Mesh based: the lowest sole vertices of the frozen rig."""
import numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/frozen/clips.npz'); PN = [str(x) for x in g['parts']]; R0 = g['R'].transpose(0, 2, 1)
for clip, stride in (('Walking', 1.72), ('Running', 3.1), ('Sprint', 4.3)):
    R, p, T = c[clip + '|R'], c[clip + '|p'], float(c[clip + '|s']); n = len(R); t = np.linspace(0, T, n); A = R @ R0; o = p - np.einsum('fjab,jb->fja', A, g['pos']); print(clip, n, 'frames; loop end to start, worst joint mm', round(float(np.linalg.norm(p[-1] - p[0], axis=1).max() * 1000), 1))
    for s in 'LR':
        k = np.isin(g['part'], [i for i, x in enumerate(PN) if x.startswith('Boot.' + s)]) & (g['v'][:, 2] < .05); v, w = g['v'][k], g['w'][k]; x = np.stack([np.einsum('vj,jab,vb->va', w, A[f], v) + w @ o[f] for f in range(n)]); x[..., 1] -= (stride * t / T)[:, None]; low = x[..., 2] < x[..., 2].min() + .012; d = []
        for f in range(n - 1):
            m = low[f] & low[f + 1]
            if m.any(): d.append((f, np.linalg.norm((x[f + 1, m, :2] - x[f, m, :2]).mean(0))))
        total = sum(b for _, b in d); print('  ', s, 'on the ground', len(d), 'steps, slide per step mm mean', round(float(np.mean([b for _, b in d]) * 1000), 1), 'worst', round(float(max(b for _, b in d) * 1000), 1), 'of', round(stride / (n - 1) * 1000), 'mm travel per step')
