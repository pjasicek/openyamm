"""Thickness of limbs and trunk of the rest body against the native bitmaps (1 sprite px = 7.746 mm). front/side = extent across the limb seen from the front / side."""
from geo import *
import sys
PX = .007746
SPR = {'upper arm': (16, None), 'forearm': (14.5, 15.5), 'wrist': (10, 10), 'thigh': (23, 24), 'knee': (17, 17), 'calf': (16, 18), 'shin low': (11.5, 12), 'neck': (22, 19), 'chest': (53, 40), 'waist': (37, 31), 'hips': (51, 33)}
def table(v, f, J, out=True):
    t = tri(f); R = {}
    def sec(a, b, u, lim):
        p = a + (b - a) * u; ax = un(b - a); d = (v[t] - p) @ ax; k = (d.min(1) < 0) & (d.max(1) > 0); q = []
        for i in range(3):
            x, y = d[k, i], d[k, (i + 1) % 3]; c = x * y < 0; w = (x[c] / (x[c] - y[c]))[:, None]; q.append(v[t[k][c, i]] * (1 - w) + v[t[k][c, (i + 1) % 3]] * w)
        q = np.vstack(q); q = q[np.linalg.norm(q - p, axis=1) < lim]; fr = un(np.cross(ax, [0, 1, 0])); sd = un(np.cross(ax, [1, 0, 0])); return np.ptp(q @ fr), np.ptp(q @ sd)
    j = lambda b: J[b]
    for n, a, b, u, lim in (('upper arm', 'upperarm01.L', 'lowerarm01.L', .55, .12), ('forearm', 'lowerarm01.L', 'wrist.L', .22, .12), ('wrist', 'lowerarm01.L', 'wrist.L', .93, .08), ('thigh', 'upperleg01.L', 'lowerleg01.L', .52, .15), ('knee', 'upperleg01.L', 'lowerleg01.L', .98, .12), ('calf', 'lowerleg01.L', 'foot.L', .28, .12), ('shin low', 'lowerleg01.L', 'foot.L', .80, .10), ('neck', 'neck01', 'head', .45, .14)): R[n] = sec(j(a), j(b), u, lim)
    hz = j('upperleg01.L')[2]; sz_ = j('upperarm01.L')[2]
    for n, z in (('chest', sz_ - .10), ('waist', hz + .10), ('hips', hz - .06)):
        q = v[np.abs(v[:, 2] - z) < .006]; q = q[(np.abs(q[:, 0]) < .24)]; q = q[~((np.abs(q[:, 0]) > .19) & (n == 'waist'))]; R[n] = np.ptp(q[:, 0]), np.ptp(q[np.abs(q[:, 0]) < .1, 1])
    if out:
        for n, (a, b) in R.items(): s = SPR[n]; print(f'{n:10s} front {a*1000:4.0f} / {s[0]*PX*1000:4.0f} ({a/s[0]/PX-1:+.0%})   side {b*1000:4.0f}' + (f' / {s[1]*PX*1000:4.0f} ({b/s[1]/PX-1:+.0%})' if s[1] else ''))
    return R
if __name__ == '__main__':
    r = np.load(P / 'work/body_rig.npz'); J = dict(zip([str(x) for x in r['bn']], r['J'])); 
    # default: the skin of the finished game mesh; `measure.py body`: the first body, before cage and sculpt
    if sys.argv[1:] == ['body']: m = Mesh.load(P / 'work/body.npz'); table(m.p['Body'][0], m.p['Body'][1], J)
    else: g = np.load(P / 'work/rig.npz'); k = [str(x) for x in g['parts']].index('Skin'); s_ = g['part'] == k; ix_ = np.cumsum(s_) - 1; f = g['f'][s_[g['f']].all(1)]; table(g['v'][s_], ix_[f], J)
