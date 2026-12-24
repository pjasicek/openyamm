"""look.py <out.png>: the crossbow against head, bandanna and hair with the head turned as the game turns it (neck and head share the turn), on frames of every clip; then pictures of the turned head."""
import sys
from clash import *
from rast import view
from paint import paint
from PIL import Image, ImageDraw
d = np.load(P / 'work/clips.npz')
def turned(R, root, yaw, pitch):
    """yaw positive to her left"""
    q = (Ro.from_rotvec([0, 0, math.radians(yaw)]) * Ro.from_rotvec([-math.radians(pitch), 0, 0])).as_rotvec() / 2; S = Ro.from_rotvec(q).as_matrix(); D_ = {b: R[:, ix[b]].copy() for b in ('B_Neck', 'B_Head')}; R = R.copy(); lc = {}
    for i, b in enumerate(NM):
        j = r.par[i]
        if j >= 0: lc[i] = np.einsum('nji,njk->nik', R[:, j], R[:, i])
    R[:, ix['B_Neck']] = S @ D_['B_Neck']; R[:, ix['B_Head']] = S @ S @ D_['B_Head']
    for b in ('B_Hair_L', 'B_Hair_R', 'B_Hair_M', 'B_Scarf_L', 'B_Scarf_R'): i = ix[b]; R[:, i] = R[:, r.par[i]] @ lc[i]
    return R, r.fk(R, root)
if __name__ == '__main__':
    T_ = [(y, q) for y in (-40, -30, -20, 0, 20, 30, 40) for q in (-25, 0, 25)]; worst = {}
    for c in [] if 'pic' in sys.argv else [x for x in sorted({k.split('|')[0] for k in d.files}) if x not in ('Dead', 'Death')]:
        n = len(d[c + '|R']); f = np.arange(0, n, 10 if n > 60 else 3); rows = []
        for y, q in T_:
            R, p = turned(d[c + '|R'][f], d[c + '|p'][f, 0], y, q); o = clash(R, p, d[c + '|bolt'][f], d[c + '|pull'][f], sets=('crossbow-head',))['crossbow-head']
            if o[0] > 1: rows.append((y, q, o[0], int(f[o[1]])))
        print(c, 'yaw, pitch, mm deep, frame:', rows or 'clear at every turn', flush=True)
    i_, F_, col = paint(r.g); rows = [[], []]; R0, r0 = d['Standing|R'][:1], d['Standing|p'][:1, 0]
    for y, q in ((0, 0), (40, 0), (-40, 0), (40, 25), (-40, 25), (40, -25), (-40, -25), (0, 25), (0, -25)):
        R, p = turned(R0, r0, y, q); X = attach.carried(r, r.skin(R, p), R, p, [1.], [1.])[0][i_]
        for k, az in enumerate((y, y + 150)): im = Image.fromarray((np.clip(view(X, F_, col, az, 0 if k == 0 else 15, p[0, ix['B_Head']] + [0, 0, .0], .44, 400, cull=True), 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 4), f'{y},{q}', fill=(255, 235, 140)); rows[k].append(np.asarray(im))
    Image.fromarray(np.concatenate([np.concatenate(x, 1) for x in rows])).save(P / sys.argv[1])
