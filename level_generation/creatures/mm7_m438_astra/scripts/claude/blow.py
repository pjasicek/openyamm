"""Claude round, attack: one donor blow carried over at full weight (trunk, both arms and the direction of the weapon), mirrored if the donor strikes with the right hand.
blow.py <key> [key...]: work/attack_donors.json says which clip a key is (names stay out of git). Writes work/cand/attack_<key>.glb = before_claude with a new Attack of the same length, hit on frame 18.
Own: planted feet with the short step of the right foot, knees by IK, head that keeps looking at the player. The stand is the first and last frame."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import motion as mo, struct
from motion import rz, rx, ry, between, ease, idx, names, bind, offset, leg, align, cap_pose, body, club
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as gf
N_, HIT = 51, 18; J = lambda k: names.index(k)
def donor(key):
    f, clip, side = json.loads((W / 'attack_donors.json').read_text())[key]; g = G('', P.parents[2] / f'anim_library/rigs/{f}.glb'); t, Wd = g.world(clip); d = {}; mir = side == 'R'; F = np.diag([-1., 1, 1])
    for k, m in Wd.items():
        if not k or not k.startswith('Bip01'): continue
        n = k.replace('Bip01 ', '').replace(' ', '_'); p = m[:, :3, 3] @ C.T; y = m[:, :3, 1] @ C.T
        if mir: p = p @ F; y = y @ F; n = {'L_': 'R_', 'R_': 'L_'}.get(n[:2], n[:2]) + n[2:] if n[:2] in ('L_', 'R_') else n
        d[n] = p
        if n == 'L_Hand': d['club'] = unit(y * (1 if side == 'R' else -1))
    if 'Pelvis' not in d: d['Pelvis'] = (d['L_Thigh'] + d['R_Thigh']) / 2
    return t, d
def frame(up, left): z = unit(up); x = unit(left - z * (left * z).sum(-1, keepdims=True)); return np.stack([x, np.cross(z, x), z], -1)       # columns: his left, back, up
def dirs(d):
    u = {s + k: unit(d[s + '_' + b] - d[s + '_' + a]) for s in 'LR' for k, a, b in (('up', 'UpperArm', 'Forearm'), ('low', 'Forearm', 'Hand'))}; u['club'] = d['club']; return u
def by_hand(p, opt, U):
    """After the hit the hand follows a drawn path (sprite ae, af): two-bone solution from the shoulder of the last pass, the elbow stays in the plane it had at the hit and turns down."""
    f = np.arange(N_ + 1); k = opt['hand']; H = PchipInterpolator([a for a, _ in k], [b for _, b in k])(np.clip(f, k[0][0], k[-1][0])); H = np.stack([gf(H[:, c], .55, mode='nearest') for c in range(3)], 1); S_, a, b = p[:, J('L_UpperArm')], .2941, .2500; o = {n: U[n].copy() for n in ('Lup', 'Llow')}; w = ease(f, *opt['take']) * ease(f, *opt['give'])
    for i in f[w > 0]:
        d = H[i] - S_[i]; L = min(np.linalg.norm(d), a + b - .004); u = unit(d); c = (a * a - b * b + L * L) / (2 * L); q = p[HIT, J('L_Forearm')] - S_[HIT]; pole = q * ease(i, 24, 18) + np.array([.55, -.15, -.85]) * ease(i, 18, 24); g = unit(pole - u * (pole @ u)); e = u * c + g * np.sqrt(max(a * a - c * c, 0)); up, lo = unit(e), unit(u * L - e); o['Lup'][i] = unit(o['Lup'][i] * (1 - w[i]) + up * w[i]); o['Llow'][i] = unit(o['Llow'][i] * (1 - w[i]) + lo * w[i])
    return o
def solve(key, opt, fix=None):
    t, d = donor(key); T = t[-1]; fine = np.linspace(0, T, 400); D = {k: PchipInterpolator(t, v)(fine) for k, v in d.items()}; u = dirs(D); c = unit(u['club'])
    # the hit: the weapon passes the line ahead of him while its end moves fastest
    tip = D['L_Hand'] + c * .3; sp = np.linalg.norm(np.gradient(tip, fine, axis=0), axis=1); a = -c[:, 1]; hit = opt.get('hit') or fine[np.argmax(np.where(D['L_Hand'][:, 1] < D['Pelvis'][:, 1], sp * np.clip(a, 0, 1), 0) * (fine < .75 * T))]; top = opt.get('top') or fine[np.argmax(np.where(fine < hit, D['L_Hand'][:, 2], -9))]
    run = opt.get('run', .30); k = [(0, 0), *opt.get('pre', []), (opt.get('up', 11), top), (HIT, hit), (HIT + run * 30 / opt.get('rate', 1.), hit + run), (opt.get('back', 44), min(T, hit + run + .55)), (N_, T)]; k = np.array(k, float); x = np.arange(N_ + 1); ph = PchipInterpolator(k[:, 0], k[:, 1])(x); S = {n: PchipInterpolator(fine, v)(ph) for n, v in D.items()}; print(key, f'donor {T:.2f} s, top {top:.2f}, hit {hit:.2f}; warp', k.round(2).tolist())
    s1 = lambda a, g=.7: gf(a, g, axis=0, mode='nearest'); U = {n: unit(s1(v)) for n, v in dirs(S).items()}; ch = frame(s1(S['Neck'] - S['Pelvis']), s1(S['L_UpperArm'] - S['R_UpperArm'])); pe = frame(np.tile([0, 0, 1.], (N_ + 1, 1)), s1(S['L_Thigh'] - S['R_Thigh'])); U['club'] = unit(PchipInterpolator(*map(np.array, zip(*opt['club'])))(x)) if 'club' in opt else U['club']; mv = s1(S['Pelvis'] - S['Pelvis'][:1]) * opt.get('move', .9); mv[:, 1] = np.where(mv[:, 1] > 0, mv[:, 1] * opt.get('back_', 1.), mv[:, 1]); mv[:, 2] *= opt.get('sink', 1.)
    M0 = pose_matrices('Standing', 0); Rs = np.array([M0[j][:3, :3] @ bind['r'][j] for j in range(len(names))]); ps = np.array([(M0[j][:3, :3] @ (bind['p'][j] * 1000) + M0[j][:3, 3]) / 1000 for j in range(len(names))])
    w = ease(x, 0, 6) * ease(x, N_, N_ - 15); ch0 = Rs[J('Spine2')]; out = []; aim = opt.get('aim'); lean0 = opt.get('lean', 1.)
    neu = rx(-opt.get('neutral', 0))
    U0 = {n: U[n].copy() for n in ('Lup', 'Llow')}
    if fix is not None: U.update(fix)
    if opt.get('clear'):                # after the blow the arm hangs in front of the thigh, not in it
        cw = np.interp(x, *zip(*opt['clear'])); cw = gf(cw, 1.2, mode='nearest')[:, None]
        for n in ('Lup', 'Llow'): U[n] = unit(U[n] + cw * np.array([0, -1., .12]))
    for i in x:
        r = np.tile(np.eye(3), (len(names), 1, 1)); p = np.zeros((len(names), 3)); wi = w[i]; wc = wi * (1 - opt.get('rise', 0) * ease(i, 21, 33)); chest = between(ch0, ch[i] @ neu, wc); a2 = min(i + 2, N_); r[0] = between(Rs[0], between(pe[a2], between(ch0, ch[a2] @ neu, w[a2]), .30), wi); p[0] = ps[0] + mv[i] * wi + np.array(PchipInterpolator(*map(np.array, zip(*[(a, b) for a, b in opt['drop']])))(i)) * [0, 0, 1]
        for n, f in (('Spine', .40), ('Spine1', .76), ('Spine2', 1.)): r[J(n)] = between(r[0], chest, f)      # the hips lead the chest by two frames
        yaw = np.degrees(np.arctan2(chest[1, 0], chest[0, 0])); pit = np.degrees(np.arcsin(np.clip(-chest[1, 2], -1, 1))); hd = rz(.15 * yaw) @ rx(np.clip(.42 * pit, -8, 20)) @ rz(0); r[J('Head')] = between(Rs[J('Head')], hd, wi); r[J('Neck')] = between(chest, r[J('Head')], .5)
        for s, e in (('L', 1), ('R', -1)):
            up, lo = U[s + 'up'][i], U[s + 'low'][i]; k_ = s + '_'
            el = np.degrees(np.arccos(np.clip(-(chest.T @ up)[2], -1, 1))); lift = max(0, el - 30) * .30; fwd = (chest.T @ up)[1] * -1; r[J(k_ + 'Clavicle')] = between(Rs[J(k_ + 'Clavicle')], chest @ rz(-e * -fwd * min(lift * .3, 12)) @ ry(-e * lift), wi)
            h = np.cross(up, lo); hx = unit(-h) if np.linalg.norm(h) > .12 else None                       # elbow axis: the forearm folds forwards about +x of the arm
            def fr(z, xx): z = unit(-z); xx = unit(xx - z * (xx @ z)); return np.stack([xx, np.cross(z, xx), z], -1)
            ref = r[J(k_ + 'Clavicle')][:, 0]; hx = ref if hx is None else hx; hx = unit(hx * 1. + ref * opt.get('soft', .25)); ua = fr(up, hx); fa = fr(lo, hx)
            if s == 'L':
                c_ = U['club'][i]; q = c_ - lo * (c_ @ lo); a_ = np.arctan2(c_ @ lo, np.linalg.norm(q)); a_ = np.clip(a_, np.radians(-28), np.radians(opt.get('wrist', 42))); q = unit(q); hf = fr(lo, np.cross(q, -lo) * -1)
                if (hf[:, 1] @ q) > 0: hf = hf @ np.diag([-1., -1, 1])
                hand = hf @ rx(np.degrees(a_)); tw = Ro.from_matrix(fa.T @ hf).as_rotvec()[2]; r[J('L_ForearmTwist')] = fa @ rz(np.degrees(tw) * .55); r[J('L_Hand')] = hand; out_tw = np.degrees(tw)
                fa = fa @ rz(np.degrees(tw) * .18)
            else: r[J('R_ForearmTwist')] = fa; r[J('R_Hand')] = fa
            r[J(k_ + 'UpperArm')] = ua; r[J(k_ + 'Forearm')] = fa
            for n in ('UpperArm', 'Forearm', 'ForearmTwist', 'Hand'): r[J(k_ + n)] = between(Rs[J(k_ + n)], r[J(k_ + n)], wi)
        if aim is not None:        # swing the whole arm about the upright so that the end of the club comes down in front of the player
            pv = p[0].copy()
            for n in ('Spine', 'Spine1', 'Spine2', 'L_Clavicle', 'L_UpperArm'): pv += r[bind['parent'][J(n)]] @ offset[J(n)]
            v = r[J('L_UpperArm')] @ offset[J('L_Forearm')] + r[J('L_Forearm')] @ offset[J('L_ForearmTwist')] + r[J('L_ForearmTwist')] @ offset[J('L_Hand')] + r[J('L_Hand')] @ (offset[J('Sword')] + club['v'][club['v'][:, 1].argmin()]); g = opt['aimw']; ww = np.interp(i, *zip(*g))
            if ww > 0:
                want = np.interp(i, *zip(*aim)) - pv[0]; l = np.linalg.norm(v[:2]); cur = np.arctan2(v[0], -v[1]); dv = np.arcsin(np.clip(want / l, -1, 1)) - cur; A = rz(np.degrees(dv) * ww)
                for n in ('UpperArm', 'Forearm', 'ForearmTwist', 'Hand'): r[J('L_' + n)] = A @ r[J('L_' + n)]
        feet = {}
        for s, e in (('L', 1), ('R', -1)):
            y = e * .008 + (-.225 * ease(i, 6, 14) * ease(i, 40, 32) if e < 0 else 0); hgt = .056 * (ease(i, 6, 10) * ease(i, 14, 10) + ease(i, 32, 36) * ease(i, 40, 36)) if e < 0 else 0; ft = rz(e * 9); r[J(s + '_Foot')] = r[J(s + '_Toe0')] = ft
            sole = body['v'][np.isin(body['part'], [s + ' heel', s + ' foot', s + ' toes'])] - bind['p'][J(s + '_Foot')]; tg = np.array([.196 * e, y, hgt - (sole @ ft.T)[:, 2].min()]); feet[s] = tg; hp = r[0] @ offset[J(s + '_Thigh')]; reach = np.sqrt(max(.01, .836 ** 2 - np.linalg.norm((tg - hp - p[0])[:2]) ** 2)); p[0, 2] = min(p[0, 2], tg[2] + reach - hp[2])
        for s, e in (('L', 1), ('R', -1)):
            th = p[0] + r[0] @ offset[J(s + '_Thigh')]; kn = leg(th, feet[s] - th, e * 9)
            for n, v in (('Thigh', kn - th), ('Calf', feet[s] - kn)): r[J(s + '_' + n)] = rz(e * 9) @ align(rz(-e * 9) @ unit(v))
        hnd = r[J('L_Hand')]; r[J('Sword')] = hnd; bendc = -np.clip(.28 * np.degrees(np.arcsin(np.clip(-chest[1, 2], -1, 1))), -12, 16)
        for j, n in enumerate(names):
            if n.startswith('L_Finger'): r[j] = hnd
            if n.startswith('Cord'): r[j] = r[0] @ rx(bendc + (5 + int(n[-1]) * 4) * np.sin(.35 * i - .28 * int(n[-1])) * wi) @ ry(-int(n[4:-2]) * .66 * (5 + int(n[-1]) * 4) * np.sin(.35 * i) * wi)
            if j: p[j] = p[bind['parent'][j]] + r[bind['parent'][j]] @ offset[j]
        for s, e in (('L', 1), ('R', -1)): a, b = J(s + '_Cap'), J(s + '_Deltoid'); p[a] = p[b] = p[J(s + '_UpperArm')]; r[a], r[b] = cap_pose(chest, r[J(s + '_Clavicle')], r[J(s + '_UpperArm')], e)
        out.append((p, r))
    p, r = map(np.stack, zip(*out)); r[0], r[-1] = Rs, Rs
    # spin of the upper arm about its own axis: spread over the wind-up, so the skin of the shoulder never twists faster than the arm swings
    j = J('L_UpperArm'); dl = Ro.from_matrix(r[1:, j] @ r[:-1, j].transpose(0, 2, 1)).as_rotvec(); spin = np.r_[0, np.cumsum(np.einsum('ij,ij->i', dl, r[:-1, j, :, 2]))]; fix = (gf(spin, opt.get('spread', 4.5), mode='nearest') - spin) * ease(x, 0, 3) * ease(x, N_, N_ - 6); r[:, j] = r[:, j] @ Ro.from_rotvec(fix[:, None] * np.array([0, 0, 1.])).as_matrix()
    for i in x: r[i, J('L_Cap')], r[i, J('L_Deltoid')] = cap_pose(r[i, J('Spine2')], r[i, J('L_Clavicle')], r[i, j], 1)
    p[0], r[0] = ps, Rs; p[-1], r[-1] = ps, Rs; return p, r, U0
def patch(src, dst, clip, p, r):
    """Writes a clip of unchanged length into a GLB; every other byte stays."""
    d = bytearray(Path(src).read_bytes()); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); o = 20 + n + 8; par = bind['parent']; q = C.T @ r @ C; x = p @ C; a = q[:, par].swapaxes(-1, -2).copy(); a[:, 0] = np.eye(3); e = x - x[:, par]; e[:, 0] = x[:, 0]; tr = (a @ e[..., None])[..., 0]; ro = a @ q; an = next(z for z in j['animations'] if z['name'] == clip); jt = j['skins'][0]['joints']; have = set()
    for c in an['channels']:
        k = jt.index(c['target']['node']); ac = j['accessors'][an['samplers'][c['sampler']]['output']]; v = j['bufferViews'][ac['bufferView']]; have.add((k, c['target']['path'])); assert ac['count'] == len(p)
        if c['target']['path'] == 'rotation': z = Ro.from_matrix(ro[:, k]).as_quat(); z[1:] *= np.cumprod(np.where((z[1:] * z[:-1]).sum(1) < 0, -1, 1))[:, None]
        else: z = tr[:, k]; ac.update(min=z.min(0).tolist(), max=z.max(0).tolist())
        z = z.astype('<f4').tobytes(); s = o + v.get('byteOffset', 0) + ac.get('byteOffset', 0); d[s:s + len(z)] = z
    for k in range(len(names)):
        if (k, 'translation') not in have: g = np.abs(tr[:, k] - np.array(j['nodes'][jt[k]].get('translation', [0, 0, 0]))).max(); assert g < 2e-3, (names[k], g)
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); body_ = bytes(d[o:]); Path(dst).write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(body_), len(js), b'JSON') + js + struct.pack('<I4s', len(body_), b'BIN\0') + body_)
OPT = {k: dict(drop=[(0, 0), (10, 0), (18, -.05), (24, -.06), (38, -.02), (51, 0)]) for k in 'ABCD'}
OPT['C'].update(pre=[(4, .075), (7.5, .20)], wrist=54, top=.36, hit=.505, up=10.0, run=.12, rate=.50, back=36, back_=.50, sink=.35, rise=.62, drop=[(0, 0), (9, -.050), (13, -.055), (18, -.075), (20, -.085), (24, -.060), (30, -.030), (38, -.012), (51, 0)], take=(18, 19.6), give=(50, 36),
    hand=[(17, (.30, -.68, 1.32)), (18, (.11, -.80, 1.22)), (19, (-.13, -.78, 1.14)), (20, (-.33, -.66, 1.08)), (21, (-.44, -.52, 1.00)), (22, (-.47, -.42, .91)), (23, (-.44, -.37, .83)), (24.5, (-.38, -.35, .765)), (26, (-.33, -.36, .745)), (29, (-.26, -.39, .775)), (33, (-.13, -.42, .80)), (38, (.09, -.40, .84)), (44, (.29, -.28, .90)), (50, (.37, -.19, .94))]); OPT['B'].update(top=.35, hit=.56); OPT['D'].update(top=.17, hit=.355, up=11)
# a bare-handed donor says nothing about the club: it trails the hand on the way up and round, and whips through on the hit (his left, back, up)
OPT['C']['club'] = [(0, (.15, -.98, .10)), (5.5, (.42, -.40, .82)), (8.4, (.25, .30, .92)), (10.4, (-.05, .48, .87)), (12, (-.30, .62, .72)), (13.5, (-.20, .80, .56)), (15, (.06, .82, .57)), (16.5, (.27, .25, .93)), (18, (-.03, -.82, .57)), (19, (-.42, -.68, .60)), (20, (-.74, -.38, .56)), (21, (-.90, -.10, .42)), (22, (-.98, .05, .20)), (23, (-.99, .06, .0)), (25, (-.97, -.10, -.14)), (28, (-.95, -.28, -.02)), (34, (-.62, -.78, .08)), (42, (0, -.99, .10)), (51, (.15, -.98, .10))]
if __name__ == '__main__':
    (W / 'cand').mkdir(exist_ok=True)
    for key in sys.argv[1:]: 
        o_ = OPT[key]; p, r, U0 = solve(key, o_)
        for _ in range(3 if 'hand' in o_ else 0): p, r, _u = solve(key, o_, by_hand(p, o_, U0))
        patch(W / 'before_claude/mm7_m438.glb', W / f'cand/attack_{key}.glb', 'Attack', p, r); np.savez(W / f'cand/attack_{key}.npz', p=p, r=r)
