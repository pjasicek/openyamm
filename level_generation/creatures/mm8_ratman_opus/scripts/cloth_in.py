"""What the cloth simulation starts from: body to collide with, vest and trousers as single layers standing off the body -> work/cloth_in.npz"""
from sdf import *
import body as B
from nb import W, pad
def region(v, f, keep):
    f = pad(f); f = f[keep(v[f].mean(1) * [1, -1, 1])]; u = np.unique(f); r = np.full(len(v), -1); r[u] = np.arange(len(u)); return v[u], r[f]
arm_t = lambda q: (np.c_[np.abs(q[:, 0]), q[:, 1:]] - B.S_) @ B.ua
fur = lambda q: .009 * ss(1.0, 1.1, q[:, 2]) * (q[:, 0] < .3)                                     # room for the fur under the vest
def body(p):
    import boots; q = B.sp(p); o = boots.form(q) - .014; return np.minimum(np.minimum(B.bare(p), smin(B.LEG(q), B.foot(q, False), .02)) - fur(q), np.maximum(o, q[:, 2] - .375))
def vest0(p):
    q = B.sp(p); d = smin(B.trunk(q), smax(B.arm(q), B.S_[0] * 0 + arm_t(q) - .16, .02), .035); d = smin(d, smin(B.LEG(q), 9., .01), .09); d = smin(d, B.tail(q, False), .05)
    return d - np.interp(q[:, 2], [.86, .97, 1.05, 1.2, 1.4], [.056, .046, .028, .022, .018]) * (1 - .45 * ss(.13, .20, q[:, 0]) * ss(1.22, 1.30, q[:, 2]))      # close on the shoulder
def ruffle(v, seed):
    """smooth, not mirrored disorder, so that no fold has a twin on the other side"""
    r = np.random.default_rng(seed); o = np.zeros_like(v)
    for k in range(3):
        for _ in range(7): o[:, k] += np.sin(v @ (r.normal(size=3) * 22) + r.uniform(0, 6.3))
    return o / 2.6
def vest_in(q):
    """> 0 inside the vest's outline: hem, arm holes, neck; metres, about true distances. q = (x, forward, z) at rest"""
    x = np.abs(q[:, 0]); y, z = q[:, 1], q[:, 2]; qq = np.c_[x, y, z]; hem = z - np.interp(y, [-.25, -.05, .05], [.925, .945, .985])
    near_ = B.arm(qq) < .038; top = ss(-.030, .025, (qq - B.S_) @ unit(np.array([.81, 0, .56]))); hole = np.where(near_ & (x > .15), -.045 + .009 * top + .008 * np.sin(q[:, 1] * 95 + 1.) * top + .006 * np.sin(q[:, 1] * 210) * top - arm_t(q), .1)      # high under the arm; over the shoulder the edge falls on the upper arm
    neck = .836 - (y * .875 + z * .484)      # square to the neck
    front = ((y - .06) * .66 - (z - 1.27) * .75) > 0; vee = (x - .112 * np.clip((z - 1.125) / (1.36 - 1.125), 0, 1.2)) * .9; vee = np.where(front & (z > 1.125), vee, np.where(front, 1.125 - z + x * .6, .1)); return np.minimum.reduce([hem, hole, neck, vee])
def pants0(p):
    q = B.sp(p); d = smin(B.trunk(q), B.LEG(q), .075); return d - np.interp(q[:, 2], [.18, .35, .50, .60, .75, .90, 1.0], [.040, .044, .034, .036, .034, .018, .010]) - .012 * np.exp(-((q[:, 0]) / .05) ** 2) * ss(.70, .82, q[:, 2]) * (1 - ss(.9, .95, q[:, 2]))
if __name__ == '__main__':
    o = {}
    v, f = surface(body, [-.62, -.45, -.02], [.62, .36, 1.52], .011, sym=True, verbose='body'); o['bv'], o['bf'] = v, pad(f); v, f = surface(lambda p: B.tail(B.sp(p), False) - .002, [-.1, .10, .5], [.1, .6, 1.02], .010, sym=True); o['tv'], o['tf'] = v, pad(f)
    v, f = surface(vest0, [-.45, -.42, .88], [.45, .36, 1.52], .0085, sym=True, verbose='vest'); v = relax(v, f, 2)
    o['vv'], o['vf'] = region(v, f, lambda q: vest_in(q) > -.022); o['vv'] = o['vv'] + ruffle(o['vv'], 8) * .006
    v, f = surface(pants0, [-.36, -.30, .17], [.36, .36, 1.03], .0090, sym=True, verbose='pants'); v = relax(v, f, 2); o['pv'], o['pf'] = region(v, f, lambda q: (q[:, 2] < .992) & (q[:, 2] > .205) & (B.tail(np.c_[np.abs(q[:, 0]), q[:, 1:]], False) > .004)); o['pv'] = o['pv'] + ruffle(o['pv'], 3) * .013 * (o['pv'][:, 2:] < .96)
    np.savez(W / 'cloth_in.npz', **o); print({k: x.shape for k, x in o.items()})
