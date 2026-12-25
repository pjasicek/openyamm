"""How calm the hanging cloth is, on the real mesh, straight from joint matrices (same measure as motion_trace/robe_wobble.py): wob.py [clips.npz] [clip ...]. measure(G-like, R, p, loop) is used by cloth.py's STAGE print."""
import sys; from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
class M:
    def __init__(s):
        g = np.load(P / 'work/rig.npz'); s.N = [str(x) for x in g['names']]; s.V, s.W, s.B, s.p0 = g['v'], g['w'], g['R'], g['pos']; dom = np.array(s.N)[s.W.argmax(1)]; s.pt = np.array([str(x) for x in g['parts']])[g['part']]; s.dom = dom
        s.sel = {l: np.flatnonzero(np.char.startswith(dom, pre)) for l, pre in (('robe', 'Skirt'), ('front', 'Front'), ('locks', 'Lock'))}
    def local(s, R, p, l):
        v = s.sel[l]; b = s.N.index('B_Spine2' if l == 'locks' else 'B_Pelvis'); X = np.zeros((len(R), len(v), 3))
        for j in np.flatnonzero(s.W[v].max(0) > 0): k = np.flatnonzero(s.W[v, j] > 0); X[:, k] += s.W[v[k], j][None, :, None] * ((s.V[v[k]] - s.p0[j]) @ s.B[j] @ R[:, j].transpose(0, 2, 1) + p[:, j][:, None])
        return (X - p[:, b][:, None]) @ R[:, b] * 1000
def rate(L, loop):
    k = np.array([1, 4, 6, 4, 1]) / 16; pad = np.concatenate([L[-3:-1], L, L[1:3]]) if loop else np.concatenate([L[:1]] * 2 + [L] + [L[-1:]] * 2); w = np.linalg.norm(L - sum(k[i] * pad[i:i + len(L)] for i in range(5)), axis=2)
    if loop: L = np.concatenate([L, L[1:2]])
    d = np.diff(L, axis=0); sp = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = ((dot < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 4)).mean(1) * 100; return rev, w, sp
def text(m, R, p, loop, tag=''):
    o = []
    for l in m.sel: r, w, sp = rate(m.local(R, p, l), loop); f, v = np.unravel_index(w.argmax(), w.shape); i = m.sel[l][v]; o.append(f'{tag:26}{l:6} turn {r.max():3.0f}% f{r.argmax() + 1:<3d}(>10: {[int(x) + 1 for x in np.flatnonzero(r > 10)]}) jump {w.max():4.0f} f{f} {m.dom[i]} z{m.V[i, 2]:.2f} 95% {np.percentile(w, 95):4.1f} top {np.percentile(sp, 99):3.0f}')
    return '\n'.join(o)
if __name__ == '__main__':
    a = sys.argv[1:]; f = a.pop(0) if a and a[0].endswith('.npz') else str(P / 'work/clips.npz'); q = np.load(f); m = M()
    for c in a or sorted({k.split('|')[0] for k in q.files}): print('==', c, q[c + '|R'].shape[0]); print(text(m, q[c + '|R'], q[c + '|p'], c in ('Walking', 'Jog', 'Standing')))
