"""The dead warrior lies on his right side: rest() lays the pose out where the fall ends, sets shoulder and hip on the floor and turns neck, legs and arms at their own joints until each one touches. The sword lies flat beside him, off the hands: flat().
Everything is measured on the real vertices. clips.py blends into this pose after the impact."""
import math
from motion import *
from scipy.optimize import brentq
import dress
GAP = .0015; own = W.argmax(1); LIE = np.array([[2, 6, 6], [8, 14, 10], [10, 18, 12], [14, 22, 14], [18, 26, 16]], float); SWV = np.load(P / 'work/props/parts/Sword.npz')['lv']
def rest(R0, root0):
    """R0 (J,3,3), root0 (3): the last pose of the fall; it only says where he lies and which way the head points. The pose itself is laid out here as on the sprite's last frame: on his right side, the studded dome up, a little over
    towards the chest, knees drawn up one behind the other, both hands on the floor in front of him. Returns the pose at rest."""
    p0 = fk(R0[None], root0[None])[0]; h = unit((p0[ix['B_Neck']] - p0[ix['B_Pelvis']]) * [1, 1, 0]); G0 = np.stack([Z, np.cross(h, Z), h], -1); G = rv(h * -math.radians(ROLL_)) @ G0      # his left up, his back = head x left
    if (G @ -Y)[2] > (G0 @ -Y)[2]: G = rv(h * math.radians(ROLL_)) @ G0
    R = np.zeros((NJ, 3, 3)); rot = {k: Ro.from_euler('zyx', v, degrees=True).as_matrix() for k, v in POSE.items()}; J = lambda *k: np.isin(own, [ix[x] for x in k]); FIN = lambda s: [n for n in NM if n.startswith(f'B_{s}_Finger')]
    for i, n in enumerate(NM): R[i] = G @ rot[n] @ BR[i] if n in rot else R[par[i]] @ BR[par[i]].T @ BR[i]      # angles against the upright body; everything else follows its parent
    root = np.array([*root0[:2], .3]); out = {}; pos = lambda: fk(R[None], root[None])[0]; low = lambda m: float(skin(R[None], pos()[None], m)[0, :, 2].min())
    def riders(): Q = R[None]; dress.elbows(Q); dress.plates(Q, False)
    def tq(n, axis, a): q = rv(np.asarray(axis) * a); i = [ix[n]] + KIDS.get(ix[n], []); R[i] = q @ R[i]
    def touch(n, tip, m, lim=1.0, at=GAP):
        """Turns joint n with everything below it up or down until the vertices m just touch, or as near as lim allows."""
        p = pos(); d = unit(p[ix[tip]] - p[ix[n]]); ax = unit(np.cross(d, Z)); keep = R.copy()
        def f(a): R[:] = keep; tq(n, ax, a); return low(m) - at
        a = np.linspace(-lim, lim, 61); y = np.array([f(x) for x in a]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:]))
        if not len(k): b = a[np.abs(y).argmin()]; f(b); return f'{math.degrees(b):.0f} (still {np.abs(y).min() * 1000:.0f} mm off)'
        k = k[np.abs(a[k]).argmin()]; r = brentq(f, a[k], a[k + 1], xtol=1e-5); f(r); return round(math.degrees(r), 1)
    for turn_ in range(3):                                 # the plate under him follows the arm, so shoulder, neck and arms are settled in turns
        riders(); ch = J('B_Spine1', 'B_L_Pauldron', 'B_R_Pauldron'); pe = isp('Girdle', 'Legs', 'Rings') & (V[:, 2] > .66); root[2] -= low(pe) - GAP; ax = np.cross(h, Z); keep = R.copy(), root.copy()      # the hip sinks nearly to the floor, the whole trunk tilts with it, the waist gives the rest
        def tilt(a): R[:] = np.einsum('ij,njk->nik', rv(ax * a), keep[0]); root[2] -= low(pe) - GAP; return low(ch) - GAP
        a = np.linspace(-.9, .9, 61); y = [tilt(x) for x in a]; k = np.flatnonzero(np.diff(np.sign(y))); k = k[np.abs(a[k]).argmin()]; b = brentq(tilt, a[k], a[k + 1]); tilt(b * (.6 if turn_ == 0 else 1)); out['tilt'] = round(math.degrees(b), 1); out['chest'] = touch('B_Spine', 'B_Spine1', ch, .5)
        if turn_ == 0:                                     # the neck gives sideways until the head comes down on the arm under it, neck and head by halves
            keep = R.copy()
            def nod(a): R[:] = keep; tq('B_Neck', ax, -a); tq('B_Head', ax, -a * .8); return low(J('B_Head')) - HEAD_
            a = np.linspace(0, .6, 41); y = np.array([nod(x) for x in a]); b = a[np.abs(y).argmin()]; out['neck'] = (round(math.degrees(b)), round(float(nod(b) + HEAD_) * 1000))
        for s in 'RL': out[s + ' leg'] = (touch(f'B_{s}_Thigh', f'B_{s}_Calf', isp('Legs') & (V[:, 2] < .72) & ((V[:, 0] > 0) == (s == 'L')), .8, KNEE[s]), touch(f'B_{s}_Calf', f'B_{s}_Foot', isp(f'Boot.{s}', f'Sole.{s}'), .9))
        f_ = unit((G @ -Y) * [1, 1, 0])
        for s in 'LR':
            fingers(R[None], s, LIE[None], hold=0.); a, hd = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_Hand']; m = J(f'B_{s}_ForearmTwist', f'B_{s}_Forearm', f'B_{s}_Hand', *FIN(s)); T = pos()[a] * [1, 1, 0] + f_ * ARM[s][0] + h * ARM[s][1] + Z * .06; pole = f_ * ARM[s][2][0] + h * ARM[s][2][1] + Z * ARM[s][2][2]
            for _ in range(6): Q = R[None]; two(Q, pos()[None], s, 'arm', T[None], unit(pole)[None]); R[hd] = R[ix[f'B_{s}_Forearm']] @ BR[ix[f'B_{s}_Forearm']].T @ BR[hd]; follow(Q, f'B_{s}_Hand'); fingers(Q, s, LIE[None], hold=0.); rolls(Q); T[2] -= low(m) - .002
            out[s + ' hand'] = touch(f'B_{s}_Hand', f'B_{s}_Finger2', J(f'B_{s}_Hand', *FIN(s)), .7, .002); Q = R[None]; rolls(Q); riders()
    d = min(0, low(slice(None)) - .0005); root[2] -= d; out['raised mm'] = round(-1000 * d, 1); print('corpse', out); z_ = skin(R[None], pos()[None])[0, :, 2]; print('corpse lowest by part mm', {k: round(float(z_[part == i].min()) * 1000) for i, k in enumerate(PARTS)}); return R, root
ROLL_ = 26                                                  # degrees over towards the chest
POSE = dict(B_Pelvis=(0, 0, 2), B_Spine=(0, 0, 10), B_Spine1=(4, 0, 18), B_Neck=(6, 0, 16), B_Head=(10, 0, 20), B_R_Thigh=(0, 0, -22), B_R_Calf=(0, 0, 34), B_R_Foot=(0, 0, 50), B_L_Thigh=(0, 0, -52), B_L_Calf=(0, 0, 22), B_L_Foot=(0, 0, 40))
HEAD_ = .045; KNEE = dict(R=.034, L=.034); ARM = dict(R=(.42, -.02, (.3, -.8, .1)), L=(.30, -.14, (-.1, -.5, .9)))      # hands: ahead of the shoulder, towards the head; elbow towards (ahead, headwards, up)
def flat(at, side):
    """The sword at rest: its origin over at (x, y), the blade pointing side degrees to his left of straight ahead; guard and one more point touch the floor. -> R, p"""
    a = math.radians(side); y = np.array([math.sin(a), -math.cos(a), 0]); best = None
    for tilt in np.radians(np.linspace(-6, 6, 241)):
        q = y * math.cos(tilt) + Z * math.sin(tilt); z = unit(Z - q * (Z @ q)); M = np.stack([np.cross(q, z), q, z], -1); h = SWV @ M.T; b, g_ = h[SWV[:, 1] > .5, 2].min(), h[SWV[:, 1] < .2, 2].min(); c = abs(b - g_)
        if best is None or c < best[0]: best = (c, M, -min(b, g_) + .001)
    return best[1], np.array([at[0], at[1], best[2]])
