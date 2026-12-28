"""Clay pictures of the game mesh (or the detailed one) in any pose. see(R, p, views) for others; posed.py stand: his stand beside the sprite, all five directions, equal scale."""
import sys, math
from motion import *
import shot
from spr import crop
from nb import load as part_, W as WK, normals, pad
SW = [part_(n) for n in ('SwBlade', 'SwGrip', 'SwCollar', 'SwPommel')]; MATS = np.array([str(x) for x in g['mat']]); PN = np.array(PARTS)[part[FC[:, 0]]]
def cards(R, p): return []
def furmat(v, f, m):
    import skin as SK, body as BB
    f = pad(f); c = v[f[:, :3]].mean(1); q = SK.B.sp(c); m = np.asarray(m, 'U12').copy(); m[(SK.furry(q) > .5) & (m == 'skin')] = 'fur'; n_ = SK.H.nosepad(SK.H.fr(c)) < .0012; m[(q[:, 1] > .33) & (q[:, 0] < .06) & (q[:, 2] > 1.27) & (m == 'skin')] = 'fur'; m[n_] = 'nose'; hd = (q[:, 1] > .33) & (q[:, 0] < .15) & (m == 'skin'); m[hd & (q[:, 1] < .60)] = 'fur'; return m
MATS = furmat(V, FC, MATS)
def meshes(R, p, sword=True, no=()):
    v = skin(R[None], p[None])[0]; k = ~np.isin(PN, no); o = [(v, FC[k], MATS[k])] + cards(R, p); j = ix['Sword']
    if sword: o += [(q.lv @ R[j].T + p[j], q.lf, q.lm) for q in SW]
    return o
HI = {}
def detailed(R, p, sword=True, names=None):
    """the detailed parts in a pose, with weights worked out on them"""
    import rig as RG
    if not HI:
        for n in PARTS:
            q = part_(n)
            if n in ('Belt', 'Pouch', 'Stud', 'StrapEnd'): tr = part_('Trousers'); RG.PC = part_('Pouch').lv.mean(0); RG.TR = RG.Src(tr.lv, RG.tris(tr.lf)[0], RG.legw(tr.lv))
            HI[n] = (q, RG.limit(RG.weights(n, q.v, q.f))); q.m = furmat(q.v, q.f, q.m)
    A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); o = []
    for n, (q, w) in HI.items():
        if names is None or n in names: o.append((np.einsum('vj,jab,vb->va', w, A, q.v, optimize=True) + w @ t, q.f, q.m))
    j = ix['Sword']; return o + ([(q.v @ R[j].T + p[j], q.f, q.m) for q in SW] if sword else [])
def around(a): a = math.radians(a); return (math.sin(a), -math.cos(a), .0)      # 0 = front, + = from his left
SPR = [0, -45, -90, -135, 180]
if __name__ == '__main__':
    import stance; R, root, w = stance.stand(); p = fk(R, root); hi = 'hi' in sys.argv; ms = detailed(R[0], p[0]) if hi else meshes(R[0], p[0]); B_ = (-.72, .72, -.03, 1.62); h = 760; rows = []
    a = [shot.small(shot.view(ms, around(q), box=B_, h=2 * h)) for q in SPR]; b = [crop(i, *B_, h) for i in range(5)]; shot.save(shot.vcat([shot.hcat(a), shot.hcat(b)]), WK / 'tmp/stand.png')
    from scipy.ndimage import binary_erosion; o = []
    for i, x in enumerate(a): k = np.abs(b[i].astype(int) - [112, 118, 126]).sum(2) > 12; e = k & ~binary_erosion(k, iterations=2); y = x.copy(); y = y[:h, :k.shape[1]]; y[e[:, :y.shape[1]]] = [255, 30, 30]; o.append(y)
    shot.save(shot.hcat(o), WK / 'tmp/over.png')
    print('height', max(m[0][:, 2].max() for m in ms[:1]).round(3))
