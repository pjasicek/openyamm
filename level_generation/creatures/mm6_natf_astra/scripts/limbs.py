"""Limb thickness beside the original picture, both 177.1 cm tall. Sprite widths were read off natfsta0 (front) and natfsta2 (right side), 253 pixels tall, one pixel 0.70 cm; model widths are cut from the posed skin of Standing frame 0, square to the limb. limbs.py [export folder]"""
import sys
from stage import *
D = P / (sys.argv[1] if len(sys.argv) > 1 else 'export'); s = Stage(D / 'mm6_natf.glb', {'LeafShield': D / 'mm6_natf_shield_astra.glb', 'ForearmBlade': D / 'mm6_natf_blade_astra.glb'}).load('Standing'); v = s.pose(0); H = v[:, 2].max(); PX = 177.1 / 253
skin = np.isin(s.labels, ['Skin', 'Lining', 'Head']); pt = lambda n: s.point(n, 0)
def cut(at, d, own, view):
    """width in cm of the skin near a plane through a point, square to the limb, seen from the front or from the side"""
    m = skin & np.array([o.startswith(own) for o in s.own]); e = edges(s.f[(m[s.f]).any(1)]); a, b = v[e[:, 0]], v[e[:, 1]]; x, y = (a - at) @ d, (b - at) @ d; h = (x > 0) != (y > 0); q = a[h] + (b[h] - a[h]) * (x[h] / (x[h] - y[h]))[:, None] - at; q = q[np.linalg.norm(q, axis=1) < .16]
    eye = np.array([0, -1., 0]) if view == 'front' else np.array([-1., 0, 0]); u = un(np.cross(d, eye)); return np.ptp(q @ u) * 100
j = lambda a, b, t: (pt(a) * (1 - t) + pt(b) * t, un(pt(b) - pt(a))); rows = []
def leg(name, a, b, own, z, sf, ss_):
    for k in 'RL':
        p, q = pt(f'B_{k}_{a}'), pt(f'B_{k}_{b}'); t = (z * H - p[2]) / (q[2] - p[2]); at = p + (q - p) * t; d = np.array([0, 0, 1.]); o = tuple(f'B_{k}_{x}' for x in own); f, si = cut(at, d, o, 'front'), cut(at, d, o, 'side'); sp = sf['RL'.index(k)]; rows.append((f'{name} {k}', z, sp * PX, f, ss_ * PX if k == 'R' and ss_ else None, si))
def arm(name, a, b, t, sf, ss_):
    for k in 'RL':
        at, d = j(f'B_{k}_{a}', f'B_{k}_{b}', t); o = (f'B_{k}_UpperArm', f'B_{k}_Forearm', f'B_{k}_Hand'); sp = sf['RL'.index(k)]; rows.append((f'{name} {k}', at[2] / H, sp * PX if sp else None, cut(at, d, o, 'front'), ss_ * PX if k == 'R' and ss_ else None, cut(at, d, o, 'side')))
S_ = {k: v_ for k, v_ in json.loads((P / 'scripts/sprite_limbs.json').read_text()).items() if k not in ('note', 'heights')}
nk = pt('B_Neck') * .5 + pt('B_Head') * .5; nk[2] = .838 * H; rows.append(('neck', nk[2] / H, S_['neck'][0] * PX, cut(nk, np.array([0, 0, 1.]), ('B_Neck', 'B_Spine1', 'B_Head'), 'front'), None, cut(nk, np.array([0, 0, 1.]), ('B_Neck', 'B_Spine1', 'B_Head'), 'side')))
arm('upper arm', 'UpperArm', 'Forearm', .60, S_['upper arm'][0], S_['upper arm'][1]); arm('forearm', 'Forearm', 'Hand', .30, S_['forearm'][0], S_['forearm'][1]); arm('wrist', 'Forearm', 'Hand', .93, S_['wrist'][0], S_['wrist'][1])
for n, a, b, own in (('thigh', 'Thigh', 'Calf', ('Thigh', 'Calf')), ('knee', 'Thigh', 'Calf', ('Thigh', 'Calf')), ('calf', 'Calf', 'Foot', ('Calf',)), ('ankle', 'Calf', 'Foot', ('Calf', 'Foot'))): z, f, si = S_[n]; leg(n, a, b, own, z, f, si)
print(f"{'part':14s} height%  sprite front  model front  diff   sprite side  model side  diff   (cm)")
for n, z, a, b, c, d in rows: g = lambda x, y: '   -       ' + f'{y:5.1f}' + '       -  ' if x is None else f'{x:5.1f}       {y:5.1f}     {100 * (y / x - 1):+4.0f}%'; print(f'{n:14s} {z * 100:5.1f}    {g(a, b)}    {g(c, d)}')

# Heights: where the joints stand, in percent of the body height; allowed 1.5.
HS = json.loads((P / 'scripts/sprite_limbs.json').read_text())['heights']; own_ = np.array([str(o) for o in s.own]); lab_ = np.array([str(o) for o in s.labels])
tip = lambda k: v[np.array([o.startswith(f'B_{k}_Finger') for o in own_]) & (lab_ == 'Skin')][:, 2].min(); of = lambda n: v[lab_ == n][:, 2]
m_ = {'shoulder top L': v[(lab_ == 'Skin') & (v[:, 0] > .15) & (v[:, 0] < .26)][:, 2].max(), 'elbow R': pt('B_R_Forearm')[2], 'elbow L': pt('B_L_Forearm')[2], 'wrist R': pt('B_R_Hand')[2], 'fingertips R': tip('R'), 'fingertips L': tip('L'), 'lower edge of the cups': of('Rim').min(),
      'knee R': pt('B_R_Calf')[2], 'knee L': pt('B_L_Calf')[2], 'ankle rings R': (of('Legging.R').min() + of('Legging.R').max()) / 2, 'ankle rings L': (of('Legging.L').min() + of('Legging.L').max()) / 2}
print(f"\n{'height of':24s} sprite   model   diff   (% of body height)")
for n, z in m_.items(): print(f'{n:24s} {HS[n]:5.1f}   {100 * z / H:5.1f}   {100 * z / H - HS[n]:+4.1f}')
