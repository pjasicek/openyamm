"""The last shaping of limbs, shared by the game mesh (build.py) and the detailed mesh (../pt/dense.py): part_of(centre, weights) names the part, swell(v, PT) thickens legs, arms and deltoid."""
from skin import *
def part_of(c, w):
    n = RIG.NM[int(w.argmax())]; s = 'L' if c[0] > 0 else 'R'
    if 'Head' in n: return 'Head'
    if 'Neck' in n: return 'Neck'
    if 'Hand' in n or 'Finger' in n: return 'Hand.' + s
    if c[2] < .19: return 'Boot.' + s
    if any(q in n for q in ('Calf', 'Thigh', 'Foot')): return 'Leg.' + s
    if any(q in n for q in ('Forearm', 'Radius')): return 'Mail.' + s
    if any(q in n for q in ('UpperArm', 'Elbow')): return 'Arm.' + s
    return 'Chest'
def swell(v, PT):
    v = v.copy()
    # lower legs as thick as on the sprite (rows.py): shin and ankle +24 to 28 % from the side and +11 to 20 % from the front, trouser legs +11 % and +2 %
    lg = np.char.startswith(PT, 'Leg') | np.char.startswith(PT, 'Boot'); z_ = v[:, 2]; kn, an = (RIG.pos[RIG.ix[f'B_L_{q}']] for q in ('Calf', 'Foot')); tt = np.clip((z_ - an[2]) / (kn[2] - an[2]), 0, 1)[:, None]; ax_ = an + (kn - an) * tt; ax_[:, 0] *= np.where(v[:, 0] > 0, 1, -1); KY = np.interp(z_, [.045, .105, .15, .22, .28, .42, .52], [0, .28, .26, .24, .16, .11, 0]); KX = np.interp(z_, [.045, .105, .15, .22, .28, .42, .52], [0, .20, .15, .11, .05, .02, 0]); v[lg, 0] += ((v[:, 0] - ax_[:, 0]) * KX)[lg]; v[lg, 1] += ((v[:, 1] - ax_[:, 1]) * KY)[lg]
    # the instep: higher and rounder, the front of the ankle runs out into the foot (table.py, rows at the joint)
    fr = ss(.0, -.035, v[:, 1] - an[1]) * ss(-.175, -.115, v[:, 1] - an[1]); v[lg, 1] -= (np.interp(z_, [.018, .035, .055, .075, .10, .13, .17], [0, .008, .020, .024, .018, .008, 0]) * fr)[lg]
    # arms (arms.py): upper arm +11 %, forearm +8 %, wrist +22 % and rounder, nothing at the shoulder and in the hand
    am = np.char.startswith(PT, 'Arm') | np.char.startswith(PT, 'Mail') | np.char.startswith(PT, 'Hand'); sg = np.where(v[:, 0] > 0, 1, -1); Y_ = v * np.c_[sg, sg * 0 + 1, sg * 0 + 1]; ja, jb, jc = (RIG.pos[RIG.ix[f'B_L_{q}']] for q in ('UpperArm', 'Forearm', 'Hand')); la, lb = np.linalg.norm(jb - ja), np.linalg.norm(jc - jb); t1 = (Y_ - ja) @ (jb - ja) / la; t2 = (Y_ - jb) @ (jc - jb) / lb; q1 = ja + np.clip(t1 / la, 0, 1)[:, None] * (jb - ja); q2 = jb + np.clip(t2 / lb, 0, 1)[:, None] * (jc - jb); on = np.linalg.norm(Y_ - q2, axis=1) < np.linalg.norm(Y_ - q1, axis=1); L_ = np.where(on, la + t2, t1); AXP = np.where(on[:, None], q2, q1); kk = np.interp(L_ / (la + lb), [.05, .15, .24, .34, .43, .55, .72, .88, .97, 1.03, 1.08], [0, .08, .10, .08, .07, .10, .08, .15, .22, .15, 0]); rr = np.linalg.norm(Y_ - AXP, axis=1); kk = kk + .58 * np.clip(1 - rr / .026, 0, 1) * np.interp(L_ / (la + lb), [.80, .93, 1.0, 1.06], [0, 1, 1, 0]); dn_ = (Y_ - AXP) / np.maximum(rr, 1e-6)[:, None]; ou_ = unit(np.array([1., 0, 0]) - unit(jb - ja) * unit(jb - ja)[0]); lf_ = L_ / (la + lb); la_ = np.clip(dn_ @ ou_, 0, 1); fb_ = np.abs(dn_[:, 1])
    # the deltoid: a cap on the outer side that ends in a point above the middle of the upper arm, a hollow below it, then triceps and biceps
    kk = kk + la_ ** 1.5 * np.interp(lf_, [.01, .07, .13, .19, .25, .30, .35, .42], [0, .07, .10, .07, .02, -.02, -.01, 0]) + fb_ ** 2 * np.interp(lf_, [.04, .10, .15, .21, .27, .33, .40], [0, .04, .045, .02, -.005, 0., .01])      # softened after STOP B: a smooth slope instead of a cap with a hollow below it
    dv = (Y_ - AXP) * (kk * am)[:, None]; v += dv * np.c_[sg, sg * 0 + 1, sg * 0 + 1]
    return v, lf_
