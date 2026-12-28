"""corrections.py -> review/stopB/0_corrections.png: the six points of the review of STOP A2 (work/before4) and the state now, beside each other."""
from geo import *
from rast import view
import eyepaint
from PIL import Image, ImageDraw
def state(D):
    g = np.load(D / 'rig_cover.npz', allow_pickle=True); ks = np.array([str(x) for x in g['parts']])[g['part']]; return dict(g=g, v=g['v'].astype(float), f=g['f'], c=g['col'][g['part']], ks=ks, cl=np.load(D / 'clips.npz'), b=Mesh.load(D / 'boulder_draw.npz').p['Boulder'])
def paint(ks): e = ks == 'Eye'; return None
def shot(s, az, el, at, size, t, f=None, rock=False, only=False, persp=0):
    X, F, C = s['v'], s['f'], s['c']
    if f is not None:
        g, c = s['g'], s['cl']; R, p = c['Attack|R'][f], c['Attack|p'][f]; X = np.einsum('vj,jab,vb->va', g['w'], R @ g['R'].transpose(0, 2, 1), s['v']) + g['w'] @ (p - np.einsum('jab,jbc,jc->ja', R, g['R'].transpose(0, 2, 1), g['pos'])); j = [str(x) for x in g['names']].index('Boulder'); bv, bf = s['b'][0], tri(s['b'][1]); X = np.vstack([X, bv @ R[j].T + p[j]]); F = np.vstack([F, bf + len(s['v'])]); C = np.vstack([C, np.tile(s['b'][2], (len(bv), 1))])
    if only: X, F, C = s['b'][0], tri(s['b'][1]), np.tile(s['b'][2], (len(s['b'][0]), 1))
    im = Image.fromarray((np.clip(view(X, F, C, az, el, at, size, 560, persp=persp, cull=True), 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((8, 6), t, fill=(255, 230, 140)); return np.asarray(im)
A, B = state(P / 'work/before4'), state(P / 'work'); rows = []
for t, vs in (('1 brow', [dict(az=0, el=0, at=(0, -.2, 1.665), size=.19), dict(az=-90, el=0, at=(0, -.18, 1.665), size=.19)]), ('2 eye corner, mouth corner and nostrils from below', [dict(az=-38, el=-8, at=(-.03, -.2, 1.65), size=.13), dict(az=-20, el=-28, at=(0, -.2, 1.57), size=.17)]), ('3 boulder', [dict(az=0, el=10, at=(0, 0, 0), size=.72, only=True), dict(az=55, el=20, at=(0, 0, 0), size=.72, only=True)]), ('4 rock at the left thigh, 0.37 and 0.40 s', [dict(az=60, el=5, at=(.05, -.50, .50), size=1.05, f=11), dict(az=60, el=5, at=(.05, -.50, .60), size=1.05, f=12)]), ('5 hairline over the ear', [dict(az=-90, el=0, at=(0, 0, 1.60), size=.36), dict(az=90, el=0, at=(0, 0, 1.60), size=.36)])):
    rows.append(np.concatenate([shot(s, t=f'{t}: {n}', **v) for v in vs for s, n in ((A, 'before'), (B, 'now'))], 1))
lk = Image.open(P / 'review/stopA/7b_look_check.png').convert('RGB'); w = 2240; lk = lk.resize((w, round(lk.height * w / lk.width)), Image.LANCZOS); im = np.asarray(lk).copy(); lk = Image.fromarray(im); ImageDraw.Draw(lk).text((8, 6), '6 look limits now yaw 18, pitch 6 (were 25 and 15): hair 39.6 mm deeper, necklace 6.6 mm in the neck', fill=(255, 230, 140)); rows.append(np.asarray(lk)); (P / 'review/stopB').mkdir(exist_ok=True); Image.fromarray(np.concatenate(rows, 0)).save(P / 'review/stopB/0_corrections.png'); print('OK')
