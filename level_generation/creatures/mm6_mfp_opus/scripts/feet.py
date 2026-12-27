"""feet.py [clips file]: knees, shoes and hip on the floor in Death, frame by frame (cm), and how far each drags while it touches."""
import sys
from anim import *
d = np.load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/clips_body.npz'); R, p = d['Death|R'], d['Death|p']; BASE_ = BASE
KN_ = {s: np.nonzero((BASE == 'Leg') & (np.linalg.norm(r.V - r.Bp[ix[f'B_{s}_Calf']], axis=1) < .09))[0] for s in 'LR'}; SH = {s: np.nonzero((BASE == 'Sandal') & np.char.endswith(PT, '.' + s))[0] for s in 'LR'}
X = r.skin(R, p); T = {}
for s in 'LR':
    for nm, q in (('knee', KN_[s]), ('shoe', SH[s])):
        x = X[:, q]; con = (x[1:, :, 2] < .022) & (x[:-1, :, 2] < .022); st = np.linalg.norm(np.diff(x[..., :2], axis=0), axis=2); T[s + nm] = (x.mean(1), x[..., 2].min(1), np.r_[0, [np.median(st[f][con[f]]) if con[f].any() else 0 for f in range(len(st))]])
if 'long' in sys.argv:
    for f in range(12, len(R)): print(f, 'pelvis', (100 * p[f, 0]).round().astype(int), ' '.join(f'{k} {100*m[f,0]:4.0f} {100*m[f,1]:4.0f} low {1000*l[f]:3.0f} drag {1000*g_[f]:3.0f} |' for k, (m, l, g_) in T.items()))
for k, (m, l, g_) in T.items(): print(k, 'drag cm: frames 16-32', round(100 * g_[16:33].sum(), 1), ' 33-45', round(100 * g_[33:].sum(), 1), ' worst frame mm', round(1000 * g_[16:].max()), 'at', int(g_[16:].argmax()) + 16, ' net 16-45 cm', round(100 * float(np.linalg.norm(m[-1, :2] - m[16, :2])), 1))
