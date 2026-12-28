"""mouth_pics.py [head|belt]: clay close-ups of work/panel (rig pose of the head kept upright) -> work/film/mouth_<name>.png"""
import sys
from geo import *; from rast import view; from PIL import Image
g = np.load(P / 'work/panel/rig_cover.npz'); c = np.load(P / 'work/panel/clips.npz'); V, F, W = g['v'], g['f'], g['w']; pn = [str(x) for x in g['parts']]; fp = g['part'][F[:, 0]]; nm = [str(x) for x in g['names']]; hd = nm.index('B_Head')
COL = dict(Skin=(.78, .58, .38), Tooth=(.95, .9, .75), Mouth=(.35, .1, .1), Tongue=(.75, .3, .3), Rope=(.7, .4, .25), Hide=(.4, .3, .22), Whisker=(.3, .25, .22), Hair=(.3, .25, .22), Eye=(.3, .7, .3)); C = np.array([COL.get(pn[i], (.5, .4, .35)) for i in fp])
def pose(n, k, still='B_Head'):
    j = nm.index(still); R, p = c[n + '|R'][k], c[n + '|p'][k]; X = np.einsum('vj,jab,vb->va', W, R @ g['R'].transpose(0, 2, 1), V) + W @ (p - np.einsum('jab,jbc,jc->ja', R, g['R'].transpose(0, 2, 1), g['pos'])); q = R[j] @ g['R'][j].T; return (X - p[j]) @ q + g['pos'][j]
def shot(X, a, e, at, S, px=620, skip=()):
    k = ~np.isin([pn[i] for i in fp], skip); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); a_, e_ = math.radians(a), math.radians(e); dv = np.array([math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_)]); k &= fn @ dv > 0; r = view(X, F[k], C[k], a, e, np.array(at), S, px, ss=2); return np.asarray(r if not isinstance(r, tuple) else r[0])
if sys.argv[1:] != ['belt']:
    rows = [[shot(pose(n, k), a, e, (0, -.15, 1.55), .26) for a, e in ((0, 0), (40, 5), (90, 0), (0, -30))] for n, k in (('Standing', 0), ('Attack', 11), ('Attack', 20), ('Attack', 31), ('Death', 20))]
    A = np.vstack([np.hstack(r) for r in rows]); Image.fromarray((A if A.dtype == np.uint8 else (np.clip(A, 0, 1) * 255).astype('u1'))).save(P / 'work/film/mouth_head.png')
if sys.argv[1:] != ['head']:
    A = np.vstack([np.hstack([shot(pose(n, k, 'B_Pelvis'), a, e, (0, 0, 1.0), .62, skip=()) for a, e in ((0, 0), (45, 10), (90, 0), (180, 0), (-60, 30))]) for n, k in (('Standing', 0), ('Walking', 9))]); Image.fromarray((A if A.dtype == np.uint8 else (np.clip(A, 0, 1) * 255).astype('u1'))).save(P / 'work/film/mouth_belt.png')
