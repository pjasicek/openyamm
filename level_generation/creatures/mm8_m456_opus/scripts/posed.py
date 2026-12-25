"""Pictures of the rigged game mesh with the sword, without Blender. import posed: posed.view(R, p, frame, dir, center=, wide=, h=); posed.film(clip, frames, dirs, out)."""
import sys
from motion import *
from nb import W as WK, normals, load as _l, Part
import shot
_p = lambda n: (lambda d: (d['lv'], d['lf'], d['lm']))(np.load(WK / f'props/parts/{n}.npz')); PROP = {n: _p(n) for n in ('Sword',)}; MAT = np.array([str(x) for x in g['mat']])
def fist(R, close=1.):
    """Right hand round the grip, left hand relaxed (0) or as given."""
    import json; G = json.loads((P / 'scripts/grip.json').read_text()); fingers(R, 'R', np.array(G['hinge'])[None] * np.reshape(close, (-1, 1, 1)), base=np.array(G['base']), hold=close); return R
def meshes(R, p, props=True, only=None):
    v = skin(R[None], p[None])[0]; m = np.ones(len(FC), bool) if only is None else np.isin(np.array(PARTS)[part[FC[:, 0]]], only); o = [(v, FC[m], MAT[m])]
    if props:
        for n, (a, f, m) in PROP.items(): o.append((a @ R[ix[n]].T + p[ix[n]], f, m))
    return o
def view(R, p, d, **k):
    """As in the game (sword in his left hand): the workshop's figure is right-handed, so the picture is taken from the mirrored side and flipped."""
    k.setdefault('up', (0, 0, 1)); k['up'] = np.asarray(k['up'], float) * [-1, 1, 1]; d = np.asarray(shot.DIR[d] if isinstance(d, str) else d, float) * [-1, 1, 1]
    if k.get('center') is not None: k['center'] = np.asarray(k['center'], float) * [-1, 1, 1]
    if k.get('box') is not None: b = k['box']; k['box'] = (-b[1], -b[0], *b[2:])
    return shot.view(meshes(R, p), d, **k)[:, ::-1]
def strip(R, p, frames, dirs, out, h=560, wide=2.3, follow=False, z=.95, ao=5, cols=None):
    rows = []
    for d in dirs: rows.append(shot.hcat([shot.small(view(R[f], p[f], d, center=(-p[f, 0, 0] if follow else 0, p[f, 0, 1] if follow else 0, z), wide=wide, h=h * 2, ao=ao)) for f in frames], 4))
    shot.save(shot.vcat(rows), out)
if __name__ == '__main__':
    R = fist(BR[None].copy()); p = fk(R, Bp[0][None]); c = p[0, ix['Sword']]; hx = BR[ix['B_R_Hand']]; F_, A_, N_ = -hx[:, 0], hx[:, 1], g['handR'][3]
    shot.save(shot.hcat([shot.small(shot.view(meshes(R[0], p[0], only=('Hand.R', 'Forearm.R'))[:2], d, up=A_, center=c, wide=.26, h=1100)) for d in (N_, -N_, F_, N_ * .7 + F_ * .7, A_ + N_ * .2)]), P / 'work/tmp/fist.png'); shot.save(shot.hcat([shot.small(view(R[0], p[0], d, h=1600)) for d in ('front', 'left', 'back')]), P / 'work/tmp/bind.png')
