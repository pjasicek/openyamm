"""Step 1: the whole man under the clothes. The MPFB cage of cage.py (its face was thrown away by the first round) set onto the rest skeleton of skel.py limb by
limb, with the girths of the sprite, one Catmull-Clark step -> work/claude/base.npz (v, f quads, W on the joints of the rig, groups lips, ears, nails)."""
import json
from geo import *
import skel
d = np.load(P / 'work/claude/cage.npz'); v, f, w, nm = d['v'].astype(float), d['f'].astype(int), d['w'].astype(float), [str(x) for x in d['names']]; J = json.loads((P / 'work/joints.json').read_text()); B = skel.rest(); IX = skel.IX
bones = [n for n in nm if n in J]; bi = [nm.index(n) for n in bones]; W = w[:, bi]; W /= np.maximum(W.sum(1), 1e-9)[:, None]; g = lambda *k: W[:, [i for i, n in enumerate(bones) if any(n.startswith(q) for q in k)]].sum(1)
PC = lambda x, q: np.interp(x, *np.array(q, float).T)
from scipy.interpolate import PchipInterpolator
def M(q): a = np.array(q, float); h = PchipInterpolator(a[:, 0], a[:, 1]); return lambda x: h(np.clip(x, a[0, 0], a[-1, 0]))
# trunk: heights by a smooth map, widths and depths of the sprite
ZM = M([(0, 0), (.4983, .483), (.8693, .922), (.96, 1.010), (1.075, 1.130), (1.197, 1.262), (1.3006, 1.366), (1.40, 1.450), (1.47, 1.512), (1.70, 1.76)]); XM = M([(.80, 1.02), (.87, 1.04), (.96, 1.16), (1.03, 1.18), (1.12, 1.17), (1.2, 1.15), (1.30, 1.13), (1.36, 1.14), (1.43, 1.16), (1.5, 1.05)]); YM = M([(.80, 1.0), (.87, 1.04), (.96, 1.12), (1.1, 1.16), (1.2, 1.18), (1.30, 1.17), (1.36, 1.16), (1.43, 1.12), (1.5, 1.)])
def trunk(p): z = p[:, 2]; yc = .010; return np.c_[p[:, 0] * XM(z), -.014 + (p[:, 1] - yc) * YM(z), ZM(z)]
def head(p): return np.c_[p[:, 0] * .925, .945 * p[:, 1] - .011, 1.736 + 1.02 * (p[:, 2] - 1.6697)]
def seg(p, a0, a1, b0, b1, rad):
    """moves a limb segment a0-a1 onto b0-b1: along by the ratio of lengths, across by the girth curve rad(share along)"""
    a0, a1, b0, b1 = map(np.asarray, (a0, a1, b0, b1)); la, lb = np.linalg.norm(a1 - a0), np.linalg.norm(b1 - b0); x, y = (a1 - a0) / la, (b1 - b0) / lb; c = np.cross(x, y); s = np.linalg.norm(c); th = math.atan2(s, x @ y); c = c / (s + 1e-20); Kx = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); R = np.eye(3) + math.sin(th) * Kx + (1 - math.cos(th)) * Kx @ Kx; q = p - a0; t = q @ x; r = (q - t[:, None] * x) @ R.T; return b0 + np.outer(t / la * lb, y) + r * rad(t / la)[:, None], R
out = trunk(p=v) * (g('root', 'spine', 'breast', 'pelvis')[:, None]); hw = g('head', 'jaw', 'oris', 'tongue', 'special', 'levator', 'eye', 'orbic', 'oculi', 'risor'); out += head(v) * hw[:, None]; nk = g('neck'); a_ = ss(1.40, 1.475, v[:, 2])[:, None]; out += (trunk(v) * (1 - a_) + head(v) * a_) * nk[:, None]
JO = {}; UP = M([(0, 1.18), (.25, 1.26), (.55, 1.28), (.75, 1.31), (.9, 1.42), (1., 1.48), (1.3, 1.40)]); LO = M([(-.2, 1.40), (0, 1.46), (.12, 1.32), (.28, 1.18), (.5, 1.13), (.8, 1.06), (1., 1.02), (1.4, 1.02)]); TH = M([(-.3, 1.06), (0, 1.10), (.4, 1.17), (.55, 1.20), (.69, 1.24), (.82, 1.23), (1, 1.15), (1.15, 1.06)]); CA = M([(-.3, 1.20), (-.15, 1.17), (0, 1.14), (.3, 1.08), (.7, 1.0), (1, 1), (1.5, 1)])
for s, k in (('L', 1), ('R', -1)):
    j = lambda b, e=0: np.array(J[f'{b}.{s}'][e]); r = lambda b: B[IX[f'B_{s}_{b}']]; S0, E0, W0 = j('upperarm01'), j('lowerarm01'), j('wrist')
    ua, Ru = seg(v, S0, E0, r('UpperArm'), r('Forearm'), UP); la, Rl = seg(v, E0, W0, r('Forearm'), r('Hand'), LO); sh = trunk(v) + (r('UpperArm') - trunk(S0[None])[0]); cl = g(f'clavicle.{s}'); sd = g(f'shoulder01.{s}'); t = ss(.03, .16, np.abs(v[:, 0]))[:, None]
    out += (trunk(v) * (1 - t * .5) + sh * t * .5) * cl[:, None] + (sh * .55 + ua * .45) * sd[:, None] + ua * g(f'upperarm01.{s}', f'upperarm02.{s}')[:, None] + la * g(f'lowerarm01.{s}', f'lowerarm02.{s}')[:, None]
    hd = [n for n in bones if n.endswith('.' + s) and n.startswith(('wrist', 'finger', 'metacarpal'))]; out += (r('Hand') + (v - W0) @ Rl.T * .98) * g(*hd)[:, None]
    JO |= {f'{n[:-2]}_{s}': np.array([r('Hand') + (np.array(J[n][e]) - W0) @ Rl.T * .98 for e in (0, 1)]) for n in hd}; H0, K0, F0 = j('upperleg01'), j('lowerleg01'), j('foot'); th, _ = seg(v, H0, K0, r('Thigh'), r('Calf'), TH); ca, _ = seg(v, K0, F0, r('Calf'), r('Foot'), CA); out += th * g(f'upperleg01.{s}', f'upperleg02.{s}')[:, None] + ca * g(f'lowerleg01.{s}', f'lowerleg02.{s}')[:, None]; out += (r('Foot') + (v - F0)) * g(f'foot.{s}', *[f'toe{i}-{q}.{s}' for i in range(1, 6) for q in (1, 2, 3)])[:, None]
# weights on the joints of the rig
Q = np.zeros((len(v), len(skel.NAMES)))
def put(joint, x): Q[:, IX[joint]] += x
z = out[:, 2]; tr = g('root', 'spine', 'breast', 'pelvis'); c1 = ss(.96, 1.05, z); c2 = ss(1.06, 1.17, z); c3 = ss(1.17, 1.29, z); put('B_Pelvis', tr * (1 - c1)); put('B_Spine', tr * c1 * (1 - c2)); put('B_Spine1', tr * c1 * c2 * (1 - c3)); put('B_Spine2', tr * c1 * c2 * c3); n0 = ss(1.415, 1.475, z); n1 = ss(1.475, 1.535, z - .35 * (out[:, 1] + .03)); put('B_Spine2', nk * (1 - n0)); put('B_Neck', nk * n0 * (1 - n1)); put('B_Head', nk * n0 * n1 + hw)
for s in 'LR':
    n = f'B_{s}_'; put(n + 'Clavicle', g(f'clavicle.{s}') + .55 * g(f'shoulder01.{s}')); put(n + 'UpperArm', .45 * g(f'shoulder01.{s}') + g(f'upperarm01.{s}', f'upperarm02.{s}')); e, h = B[IX[n + 'Forearm']], B[IX[n + 'Hand']]; t = (out - e) @ un(h - e) / np.linalg.norm(h - e); x = g(f'lowerarm01.{s}', f'lowerarm02.{s}'); a = ss(.25, .85, t); put(n + 'Forearm', x * (1 - a)); put(n + 'ForearmTwist', x * a)
    put(n + 'Hand', g(f'wrist.{s}', *[f'metacarpal{i}.{s}' for i in range(1, 6)])); [put(f'{n}Finger{i - 1}{q}', g(f'finger{i}-{q}.{s}')) for i in range(1, 6) for q in (1, 2, 3)]
    put(n + 'Thigh', g(f'upperleg01.{s}', f'upperleg02.{s}')); put(n + 'Calf', g(f'lowerleg01.{s}', f'lowerleg02.{s}')); put(n + 'Foot', g(f'foot.{s}')); put(n + 'Toe0', g(*[f'toe{i}-{q}.{s}' for i in range(1, 6) for q in (1, 2, 3)]))
tot = Q.sum(1); print('weights', tot.min().round(3), tot.max().round(3)); Q /= np.maximum(tot, 1e-9)[:, None]; G = np.stack([w[:, nm.index(n)] for n in ('lips', 'ears', 'fingernails')], 1); out[:, 2] -= 0
V, F, A = cc(out, f, 1, np.hstack([Q, G])); np.savez_compressed(P / 'work/claude/base.npz', v=V, f=F, W=A[:, :-3].astype('f4'), G=A[:, -3:].astype('f4'), **{'J_' + k: q for k, q in JO.items()}, eye=head(np.array([J['eye.L'][0]]))[0]); print('base', V.shape, F.shape, V.min(0).round(3), V.max(0).round(3))
if __name__ == '__main__':
    t = tri(F); c = np.full((len(t), 3), .55); sheet([view(V, t, c, az, 0, (0, 0, .87), 1.8, 760, wh=.7) for az in (0, -90, 180)] + [view(V, t, c, az, 0, (0, -.05, 1.58), .42, 760, wh=.7) for az in (0, -45, -90)], 3, P / 'work/tmp/base.png'); print(P / 'work/tmp/base.png')
