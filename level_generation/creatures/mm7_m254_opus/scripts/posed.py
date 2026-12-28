"""posed.py out.png [pose=name] [views] [c=x,y,z,wide]: the rigged game mesh in clay. Poses are written here: rest, up (both arms overhead), side, squat, kick, fist. Imported: draw(verts, ...)"""
import sys, json
from motion import *
import shot
MATS = np.array([str(x) for x in g['mat']])
def draw(v, d, h=1200, **k): return shot.small(shot.view([(v, FC, MATS)], shot.DIR[d] if isinstance(d, str) else d, h=h, ao=k.pop('ao', 8), **k))
def arm(R, s, up_, out, fwd, bent):
    """upper arm: elevation above hanging (degrees), plane: fwd 1 = in front, out 1 = sideways; bent elbow degrees"""
    k = 1 if s == 'L' else -1; a = math.radians(up_); h = unit(np.array([out * k, -fwd, 0.])); u = h * math.sin(a) + np.array([0, 0, -1.]) * math.cos(a); hg = unit(np.cross(-h if False else np.array([0, 0, 1.]), h) * 1.); 
    e = math.radians(bent); hin = unit(np.cross(h, [0, 0, 1.])) if abs(h[0]) < .9 else np.array([k * 0, 1., 0]) * 0 + unit(np.cross(u, [0, -1., 0])); f = rv(hin * e) @ u if True else u
    if (f @ [0, -1, 0]) < (u @ [0, -1, 0]) and abs(h[0]) >= .9: f = rv(-hin * e) @ u
    hin = hin if hin[0] > 0 or abs(hin[0]) < .3 and hin[2] * k < 0 else hin
    for n, dd in (('UpperArm', u), ('Forearm', f), ('Hand', f)):
        i = ix[f'B_{s}_{n}']; q = minrot(-BR[i][:, 0], dd); R[0, i] = q @ BR[i]
def pose(name):
    R = BR[None].copy(); root = Bp[:1].copy()
    if name == 'up': arm(R, 'L', 165, .5, .8, 40); arm(R, 'R', 150, .3, .9, 80)
    if name == 'side': arm(R, 'L', 95, 1, 0, 10); arm(R, 'R', 110, 1, .3, 90)
    if name == 'fwd': arm(R, 'L', 90, 0, 1, 5); arm(R, 'R', 70, -.4, 1, 60)
    if name in ('squat', 'kick'):
        for s, a, b in (('L', 85, 105), ('R', (70 if name == 'squat' else -20), (95 if name == 'squat' else 30))):
            for n, r in (('Thigh', -a), ('Calf', b - a), ('Foot', 0), ('Toe0', 0)): i = ix[f'B_{s}_{n}']; R[0, i] = rv(X * math.radians(r)) @ BR[i]
    for s in 'LR':
        for k in KIDS[ix[f'B_{s}_Hand']]: R[:, k] = R[:, par[k]] @ BR[par[k]].T @ BR[k]
        if name in ('up', 'fwd', 'fist'): fingers(R, s, np.array(FJ['hinge'], float), np.array(FJ['base'], float) * ([1, 1, 1] if s == 'L' else [1, -1, -1]))
    rolls(R); halves(R); p = fk(R, root); return skin(R, p)[0]
FJ = json.loads((P / 'scripts/fist.json').read_text())
FIST = [[18, 30, 40], [82, 98, 62], [84, 100, 62], [86, 100, 62], [88, 98, 60]]
if __name__ == '__main__':
    kw = {}; vs = 'front,q,left,back'
    for a in sys.argv[2:]:
        if a.startswith('c='): q = list(map(float, a[2:].split(','))); kw = dict(center=q[:3], wide=q[3])
        elif a.startswith('pose='): pass
        else: vs = a
    name = next((a[5:] for a in sys.argv if a.startswith('pose=')), 'rest'); v = pose(name); shot.save(shot.hcat([draw(v, d, h=1500, **kw) for d in vs.split(',')]), sys.argv[1])
