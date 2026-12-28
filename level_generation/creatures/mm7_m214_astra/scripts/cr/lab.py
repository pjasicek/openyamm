"""Pictures of the bare head from the cage: lab.py out.png [k]"""
import sys, json
from mh import *; import body, face, fast
T = json.loads((P / 'scripts/cr/shape.json').read_text()); V, F, J, names, W = body.fitted(T); eye = J['eye.L'][0]; B = face.finish(V, eye) if len(sys.argv) < 3 else V
from headpic import colours, eyes
S1, F1 = subdivide(NB, F.tolist()); v = S1 @ B; S2, F2 = subdivide(len(v), F1.tolist()); h = np.nonzero((v[:, 2] > 1.42))[0]; v2 = S2 @ v; f = tris(F2); c0 = v2[f].mean(1); k = (c0[:, 2] > 1.40) & (np.abs(c0[:, 0]) < .16); f = f[k]
rad = np.median(np.linalg.norm(B[np.unique(np.concatenate(face.ID['LID'][:2]))] - eye, axis=1)) - .0003; ev, ef, ec = eyes(eye, rad); col = colours(v2, f, B, eye); N = fast.vnormals(v2, f); vv = np.vstack([v2, ev]); ff = np.vstack([f, ef + len(v2)]); cc = np.vstack([col, ec]); at = (0, eye[1] + .06, eye[2] - .012)
fast.save([[fast.draw(vv, ff, cc, a, 0, at, .29, 800, 2, persp=1.0) for a in (0, -40, -90)], [fast.draw(vv, ff, cc, a, e, at, .29, 800, 2, persp=1.0) for a, e in ((0, 25), (0, -25), (150, 0))]], sys.argv[1]); print('eye', eye, 'rad', rad, 'chin', B[(np.abs(B[:, 0]) < .003) & (B[:, 1] < -.06)][:, 2].min())
