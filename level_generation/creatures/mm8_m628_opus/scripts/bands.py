"""Panel 2 points 16 and 23: outer faces of thigh bands and ankle strap against what lies under them, every 2nd frame of every clip: length of the longest crossing edge piece, mm (0 = cloth nowhere through). And how far the bands' edges stand off. bands.py [state folder]"""
import sys; from pathlib import Path; A_ = sys.argv[1:]; sys.argv = [sys.argv[0], 'none']; H_ = str(Path(__file__).with_name('panel.py')); sys.path.insert(0, str(Path(__file__).parent))
src = open(H_).read().rsplit('main()', 1)[0].replace('__file__', repr(H_)); exec(compile(src, 'panel.py', 'exec'))
from glbpose import Fin
m = Fin(A_[0] if A_ else None); c0 = np.array([-.085, .003]); bad = 0
for b, under, c in (('Band.0', ('Breeches.R',), c0), ('Band.1', ('Breeches.R',), c0), ('Belt.ankle', ('Boot.shaft', 'Shoe.R'), np.array([-.0855, .003]))):
    f = m.fs(b); r = m.rest; n = np.cross(r[f[:, 1]] - r[f[:, 0]], r[f[:, 2]] - r[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; q = r[f].mean(1)[:, :2] - c; q /= np.linalg.norm(q, axis=1)[:, None]; o = f[(n[:, :2] * q).sum(1) > .5]; u = m.fs(*under); line = []
    for cl in m.names:
        if cl == 'Dead': continue
        w = [(cross(m.pose(cl, k)[0], o, u)[0], k) for k in range(0, m.length(cl) + 1, 2)]; w = max(w); line.append((cl, round(float(w[0]), 1), w[1])); bad += w[0] > .5
    print(b, len(o), 'outer faces', line)
print('GATE', 'ok' if not bad else 'FAILED')
