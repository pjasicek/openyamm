"""The dead mercenary lies face down: rest() takes one pose of the fall, sets the trunk on the floor and turns head, legs and arms at their own joints until each one touches; the sword lies flat on its side beside his right fist, still in it.
Everything is measured on the real vertices. clips.py blends into this pose after the impact."""
import math
from motion import *
import dress
from scipy.optimize import brentq
GAP = .0015; FLAT = np.array([[4, 4, 4], [2, 6, 4], [2, 8, 4], [2, 8, 6], [4, 10, 6]], float); own = W.argmax(1)
SWV = np.load(P / 'work/props/parts/Sword.npz')['lv']
def rest(R, root, K_SW, wield_flat, log=True):
    """R (J,3,3), root (3) -> the pose at rest."""
    R, root = R.copy(), root.copy(); out = {}; J = lambda *k: np.isin(own, [ix[x] for x in k]); FIN = lambda s: [n for n in NM if n.startswith(f'B_{s}_Finger')]
    pos = lambda: fk(R[None], root[None])[0]
    def low(m): return float(skin(R[None], pos()[None], m)[0, :, 2].min())
    def tq(n, axis, a): q = Ro.from_rotvec(np.asarray(axis) * a).as_matrix(); i = [ix[n]] + KIDS.get(ix[n], []); R[i] = q @ R[i]
    def touch(n, tip, m, lim=1.0, at=GAP, axis=None):
        """Turns joint n with everything below it up or down until the vertices m just touch."""
        p = pos(); d = unit(p[ix[tip]] - p[ix[n]]); ax = unit(np.cross(d, Z)) if axis is None else axis; keep = R.copy()
        def f(a): R[:] = keep; tq(n, ax, a); return low(m) - at
        a = np.linspace(-lim, lim, 61); y = np.array([f(x) for x in a]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:]))
        if not len(k): R[:] = keep; print('corpse: no contact for', n, y.round(3)[[0, 30, 60]]); return 0.
        k = k[np.abs(a[k]).argmin()]; r = brentq(f, a[k], a[k + 1], xtol=1e-5); f(r); return round(math.degrees(r), 1)
    p0 = pos(); ax = unit(p0[ix['B_Neck']] - p0[ix['B_Pelvis']]); lat = (R[ix['B_Spine1']] @ BR[ix['B_Spine1']].T)[:, 0]; e = unit(np.cross(ax, Z)); a_ = math.atan2(np.cross(lat, e) @ ax, lat @ e); a_ = a_ if abs(a_) < 1.6 else math.atan2(np.cross(lat, -e) @ ax, lat @ -e); a_ -= math.copysign(math.radians(7), a_); R[:] = np.einsum('ij,njk->nik', Ro.from_rotvec(ax * a_).as_matrix(), R); out['roll'] = round(math.degrees(a_))      # he rolls onto his chest, seven degrees short of flat
    trunk = J('B_Pelvis', 'B_Spine', 'B_Spine1', 'Skirt1', 'Skirt2', 'Skirt8') & (V[:, 2] > .80); root[2] -= low(trunk) - GAP; head = J('B_Head')
    # chest and pelvis both on the ground: the trunk tips about the hips until the chest touches too
    ch, pe = J('B_Spine1', 'B_L_Pauldron', 'B_R_Pauldron'), isp('Tunic', 'Tabs') & (V[:, 2] < 1.02)
    leg_ = lambda s: (touch(f'B_{s}_Thigh', f'B_{s}_Calf', isp(f'Trousers.{s}') & (V[:, 2] < .80), at=.038), touch(f'B_{s}_Calf', f'B_{s}_Foot', J(f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0') & (V[:, 2] < .42)))
    pe = isp('Tunic', 'Belt', 'Buckle') & (V[:, 2] > .84) & (V[:, 2] < 1.05)      # belly and belt carry him, the skirt below is pressed flat
    for _ in range(5): out['chest'] = touch('B_Spine', 'B_Spine1', ch, .6); root[2] -= min(low(pe), low(ch)) - GAP
    out['head'] = touch('B_Neck', 'B_Head', head)
    for s in 'LR': out[s + ' leg'] = leg_(s)
    Q = R[None].copy(); dress.skirts(Q, root[None], False, name='corpse', floor=True); SKJ = [i for i, n in enumerate(NM) if n.startswith(('Skirt', 'Tab'))]; R[SKJ] = Q[0][SKJ]
    # the free arm lies beside him, palm down: two-bone IK to a place on the floor, height by contact
    LA = isp('Hand.L', 'Cuff.L', 'Forearm.L', 'Elbow.L', 'Spikes.L', 'Crook.L', 'UpperArm.L'); sh = pos()[ix['B_L_UpperArm']]; up_ = unit(ax * [1, 1, 0]); outw = unit(np.cross(Z, up_)); outw = outw if outw @ (pos()[ix['B_L_UpperArm']] - pos()[ix['B_R_UpperArm']]) > 0 else -outw; k0 = R.copy()
    def left(z, bend_, el):
        R[:] = k0; tg = np.array([sh[0], sh[1], 0]) + outw * .20 - up_ * bend_ + Z * z; Q = R[None].copy(); two(Q, fk(Q, root[None]), 'L', 'arm', tg[None], unit(outw * 1. + up_ * .25 + Z * el)[None]); R[:] = Q[0]; F = -R[ix['B_L_Forearm']][:, 0]; F = unit(F * [1, 1, .25]); A = unit(np.cross(F, Z) if np.cross(F, Z) @ up_ * -1 < 9 else 0); A = np.cross(np.cross(F, A), F); N = np.cross(F, A)
        if N[2] > 0: A = -A
        hd_ = [np.stack([-F, a_, np.cross(-F, a_)], -1) for a_ in (A, -A)]; jf, jh = ix['B_L_Forearm'], ix['B_L_Hand']; tw = [abs(float(twistang((R[jf].T @ M @ BR[jh].T @ BR[jf])[None])[0])) for M in hd_]; R[jh] = hd_[int(np.argmin(tw))]      # palm up or down, whichever the forearm already shows
        [R.__setitem__(i, R[par[i]] @ BR[par[i]].T @ BR[i]) for i in KIDS[ix['B_L_Hand']]]; fingers(R[None], 'L', FLAT[None]); q = R[None]; rolls(q); i = ix['B_L_Elbow']; R[i] = slerpR(q[:, ix['B_L_UpperArm']] @ BR[ix['B_L_UpperArm']].T, q[:, ix['B_L_Forearm']] @ BR[ix['B_L_Forearm']].T, np.array([.5]))[0] @ BR[i]; return low(LA)
    best = None
    for bend_ in (.26, .32, .38):
        for el in (-.3, 0, .3, .6):
            zz = np.linspace(.02, .16, 15); y = [left(z, bend_, el) - GAP for z in zz]; k = next((i for i in range(14) if y[i] < 0 <= y[i + 1]), None)
            if k is None: continue
            z = brentq(lambda q: left(q, bend_, el) - GAP, zz[k], zz[k + 1], xtol=1e-4); left(z, bend_, el); h = low(isp('Hand.L')); c_ = h + .3 * abs(z)
            if best is None or c_ < best[0]: best = (c_, z, bend_, el, h)
    left(*best[1:4]); out['L arm'] = [round(float(x), 3) for x in best[1:]]
    out['R arm'] = touch('B_R_UpperArm', 'B_R_Forearm', J('B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Elbow'), at=.004); hand = J('B_R_Hand', *FIN('R')); cuff = J('B_R_ForearmTwist', 'B_R_Forearm'); start = R.copy(); best = None
    for up in np.radians(np.arange(-8, 50, 2.)):           # forearm height, blade lean and dip: whatever lets hand, hilt and tip touch with the least wrist bend
        R[:] = start; p = pos(); d = unit(p[ix['B_R_Hand']] - p[ix['B_R_Forearm']]); tq('B_R_Forearm', unit(np.cross(d, Z)), up); arm = R.copy()
        if low(cuff) < -.0005: continue
        for turn_ in np.radians([-25, -10, 5, 20, 35]):
            for lean in np.radians(np.arange(-30, 31, 7.5)):
                for dip in np.radians(np.arange(-3, 10, 1.)):
                    R[:] = arm; wield_flat(R, turn_, lean, dip); p = pos(); C = SWV @ R[ix['Sword']].T + p[ix['Sword']]; tip, hilt = C[SWV[:, 1] > .5, 2].min(), C[SWV[:, 1] < .10, 2].min(); hl = low(hand); m = min(C[:, 2].min(), hl); q = R[ix['B_R_Forearm']].T @ R[ix['B_R_Hand']]; q0 = BR[ix['B_R_Forearm']].T @ BR[ix['B_R_Hand']]; bn = math.degrees(math.acos(np.clip(q[:, 0] @ np.array([1., 0, 0]), -1, 1)))
                    cost = 3 * abs(tip - GAP) + 2 * abs(min(hilt, hl) - GAP) + 60 * max(0, -m) + .004 * max(0, bn - 28) + .0004 * bn
                    if best is None or cost < best[0]: best = (cost, R.copy(), dict(up=round(math.degrees(up)), turn=round(math.degrees(turn_)), lean=round(math.degrees(lean)), dip=round(math.degrees(dip)), tip_mm=round(tip * 1000, 1), hilt_mm=round(hilt * 1000, 1), hand_mm=round(hl * 1000, 1), wrist=round(bn)))
    R[:] = best[1]; out['sword'] = best[2]; print('corpse', out); z_ = skin(R[None], pos()[None])[0, :, 2]; print('corpse lowest by part mm', {k: round(float(z_[part == i].min()) * 1000) for i, k in enumerate(PARTS) if z_[part == i].min() < .02}); return R, root
