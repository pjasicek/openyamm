"""shoulder_checker.py [out]: the frames with the largest shoulder stretch, close, in grey with a 2.5 cm checker that lies on the skin at rest: row = clip and frame, front | from his right front | right armpit from below | back"""
import sys
from kit import *
from strip import *
o = np.load(P / 'work/clips.npz'); C = []; f = r.F[r.part[r.F[:, 0]] == 0]; E = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(r.V[E[:, 0]] - r.V[E[:, 1]], axis=1); k = L0 > .008; E, L0 = E[k], L0[k]
own = np.array(NM)[r.W.argmax(1)]; sh = np.array([('Clavicle' in x) or ('UpperArm' in x) for x in own])[E].any(1); E, L0 = E[sh], L0[sh]
def paint(q, i, c): return np.where(((np.floor(q / .025).sum(1) % 2) > 0)[:, None], .72, .36) * np.ones(3)
for c, fr in (('Standing', 0), ('Cast', None), ('Death', None), ('Hit', None), ('Attack', None)):
    R, p = o[c + '|R'], o[c + '|p']; s = np.array([np.linalg.norm(x[E[:, 0]] - x[E[:, 1]], axis=1) / L0 for x in r.skin(R, p)]); fr = int(s.max(1).argmax()) if fr is None else fr; X = r.skin(R[fr:fr + 1], p[fr:fr + 1])[0]; w = s[fr]; a = p[fr, ix['B_R_UpperArm']] * .75 + p[fr, ix['B_Spine2']] * .25
    print(c, fr, 'max', w.max().round(2), 'edges over 2:', int((w > 2).sum()), 'over 2.5:', int((w > 2.5).sum()), 'of', len(w), 'p99', np.percentile(w, 99).round(2))
    for az, el in ((0, 0), (-50, 5), (-35, -35), (180, 5)): im = rast.view(X, f, (.6, .6, .6), az, el, tuple(a), .62, 560, wh=1., paint=paint, rest=r.V); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((6, 4), f'{c} frame {fr}  stretch max x{w.max():.2f}', fill=(255, 255, 0)); C.append(np.asarray(im) / 255.)
rast.sheet(C, 4, sys.argv[1] if len(sys.argv) > 1 else P / 'review/stopB/0_shoulder_checker.png')
