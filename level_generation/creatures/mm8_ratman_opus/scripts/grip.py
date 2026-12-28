"""How the right hand holds the sword: place and tilt of the grip in the hand, the bend of every finger joint, the swing of the thumb's base. Contact: each finger member lies on the grip with its pads. Writes grip.json; run rig.py again afterwards.
grip.py show: pictures from four sides."""
import json, sys
from scipy.optimize import least_squares
from motion import *
import body as B
G = g['handR']; w0, F_, A_, N_ = G; FAN = np.c_[F_, A_, N_]; RG = .0152; HRI = ix['B_R_Hand']
def chain(curl, base):
    """hand at rest: world points of every finger: base, joints, tip"""
    R = BR[None].copy(); fingers(R, 'R', curl[None], base=base); p = fk(R, Bp[:1]); o = {}
    for f in FN: k = [ix[f'B_R_Finger{f}{i}'] for i in ('', '1', '2')]; tip = p[0, k[2]] - R[0, k[2]][:, 0] * np.linalg.norm(B.FING[f][3] - B.FING[f][2]); o[f] = np.array([p[0, i] for i in k] + [tip])
    return o, R, p
def unpack(x):
    org = np.array([x[0], .004, x[1]]); d = np.array([math.sin(x[2]), math.cos(x[2]), x[3]]); d /= np.linalg.norm(d); base = np.zeros((4, 3)); base[0] = x[4:7]; c = np.zeros((4, 3)); c[0] = [0, x[7], x[8]]; c[1:] = x[9:18].reshape(3, 3); return org, d, base, c
def cost(x):
    org, d, base, c = unpack(x); o, *_ = chain(c, base); a = w0 + FAN @ org; dw = FAN @ d; r = []
    dist = lambda q: np.linalg.norm(q - a - ((q - a) @ dw)[:, None] * dw, axis=1)
    for i, f in enumerate(FN):
        P_ = o[f]; rr = B.FR[f]
        for k in range(3):
            q = P_[k] + np.outer([.35, .75], P_[k + 1] - P_[k]); e = dist(q) - RG - (rr[k] * .96 if k else rr[k]); w = (.35 if k == 0 else 1.) if f != '0' else (.3, .8, 1.)[k]; e = np.where(e < 0, e * 3, e); r += list(w * e * 100)
    q = (o['0'][2] + o['0'][3]) / 2; t = (o['1'][1] + o['1'][2]) / 2; r += [.25 * 100 * max(0, np.linalg.norm(q - t) - .030)]      # the thumb closes over the first finger
    pz = dist((w0 + FAN @ np.array([.055, 0, 0]))[None])[0]; r += [100 * (pz - RG - .0185)]                      # the grip lies in the palm
    r += list(.02 * (x[9:18] - .9)) + list(.03 * x[4:7]) + [.02 * (x[7] - .4), .02 * (x[8] - .4)]; return np.array(r)
if __name__ == '__main__':
    J = P / 'scripts/grip.json'
    if 'show' not in sys.argv:
        x0 = np.r_[.080, .034, .30, .0, .2, -.2, .2, .4, .4, [.9, 1., .6] * 3]; D = math.radians
        lo = np.r_[.060, .022, .22, -.10, [-1.1] * 3, 0, 0, [0, D(15), D(5)] * 3]; hi = np.r_[.100, .050, .42, .10, [1.1] * 3, D(60), D(70), [D(85), D(100), D(70)] * 3]
        def deg(x): y = x.copy(); return y
        def cost2(x): y = x.copy(); y2 = y.copy(); return cost(np.r_[y2[:7], np.degrees(y2[7:])]) if False else cost_deg(x)
        def cost_deg(x):
            y = x.copy(); y[7:] = np.degrees(x[7:]); r = cost(y); n = len(r); r[-14:-5] = .15 * (x[9:18] - .9); r[-2:] = .1 * (x[7:9] - .4); return r
        s = least_squares(cost_deg, x0, bounds=(lo, hi), max_nfev=300); y = s.x.copy(); y[7:] = np.degrees(y[7:]); org, d, base, c = unpack(y); e = np.array([1., 0, 0]); e = e - (e @ d) * d; print('cost', round(s.cost, 3), 'origin', org.round(4), 'blade', d.round(3), '\nthumb base', base[0].round(2), '\n', c.round(0)); J.write_text(json.dumps(dict(origin=org.tolist(), axes=[(e / np.linalg.norm(e)).tolist(), d.tolist()], base=base.tolist(), hinge=c.tolist()), indent=1))
    else:
        import posed as PO, shot; q = json.loads(J.read_text()); R = BR[None].copy(); fingers(R, 'R', np.array(q['hinge'])[None], base=np.array(q['base'])); p = fk(R, Bp[:1]); c = w0 + FAN @ np.array([.07, 0, .015]); ims = []
        for f_ in (PO.detailed, PO.meshes) if 'hi' in sys.argv else (PO.meshes,): ms = f_(R[0], p[0]); ims.append(shot.hcat([shot.small(shot.view(ms, d_, up=F_, h=1100, center=c, wide=.30)) for d_ in (N_, -N_, A_ + .3 * N_, -A_ + .5 * N_)]))
        shot.save(shot.vcat(ims), P / 'work/tmp/grip.png')
