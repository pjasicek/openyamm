"""Step 2c: the thief's clips. Hips, trunk and fighting arms come from the donor (the installed model's clips, world rotations on our joints); the stand is the sprite's own (the bind pose), the arms of the
gaits hang as in the sprite, lunges and steps are ours, both wrists are solved from the forearm and the donor's blade direction, never copied. The cloak comes later (cloak_sim.py, cloak_fit.py).
Reads work/rig0.npz, donor.npz, grip_close.json; writes work/body_clips.npz (world matrices per joint, |S scale per joint, |s seconds). clips.py [clip ...] redoes only these."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import plant, calm; g = np.load(P / 'work/rig0.npz'); d = np.load(P / 'work/donor.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; V, W = g['v'], g['w']; PT = np.array([str(x) for x in g['parts']])[g['part']]
dn = [str(x) for x in d['names']]; DJ = [dn.index(str(x)) if str(x) else -1 for x in g['donor']]; B = 'Bip01 '; j_ = lambda n: ix[B + n]; loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(len(NM))]); NJ = len(NM); BLJ = {'R': ix['Ybasesword'], 'L': ix['Ybasedagger']}; TURN = {ix[k]: np.array(v) for k, v in json.loads((P / 'work/grip_close.json').read_text())['turn'].items()}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True); rv = lambda a: Ro.from_rotvec(a).as_matrix(); about = lambda ax, a: rv(np.outer(np.atleast_1d(a), ax)); X_, Z_ = (1., 0, 0), (0, 0, 1.)
leg = lambda p, a, b, c: np.linalg.norm(p[a] - p[b]) + np.linalg.norm(p[b] - p[c]); DI = lambda n: dn.index(B + n); K = leg(Bp, j_('L Thigh'), j_('L Calf'), j_('L Foot')) / leg(d['bind_p'], DI('L Thigh'), DI('L Calf'), DI('L Foot')); PZ = d['Standing|p'][0, DI('Pelvis')]; print('leg ratio', round(K, 3))
def fk(R, root):
    p = np.zeros((len(R), R.shape[1], 3))
    for i in range(R.shape[1]): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel): A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def twist(q): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., 0], r[..., 3])
def soft(x, lo, hi, k=.12): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def donor(name, dur, fps, warp=None, close=False):
    R, p, t = d[name + '|R'], d[name + '|p'], d[name + '|t']; n = round(dur * fps) + 1; tn = np.linspace(0, dur, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / dur
    if warp: src = gaussian_filter1d(src, .02 * fps, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
    src = np.clip(src, 0, t[-1]); return np.stack([Slerp(t, Ro.from_matrix(R[:, k]))(src).as_matrix() for k in range(R.shape[1])], 1), np.stack([[np.interp(src, t, p[:, k, c]) for c in range(3)] for k in range(p.shape[1])], 0).transpose(2, 0, 1), tn
def body(R, p):
    """Donor rotations on our joints, pelvis path scaled to our legs."""
    o = np.repeat(BR[None], len(R), 0)
    for i, k in enumerate(DJ):
        if k >= 0: o[:, i] = R[:, k]
    return o, (p[:, DI('Pelvis')] - PZ) * K + Bp[0]
GRIP = {'R': None, 'L': None}
def fill(R, close={}):
    """Joints that only follow: twist joints, fingers (close: how far each fist is shut), daggers, pouch."""
    n = len(R); Q = lambda i: R[:, i] @ BR[i].T
    for s in 'LR':
        c, u, f, h = (j_(f'{s} {x}') for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand'))
        for t, base, a_, b_, k in ((f'{s} UpperArmTwist', u, c, u, -.55), (f'{s} ForearmTwist', f, f, h, .8)): a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, base], Q(b_) @ Q(a_).transpose(0, 2, 1), R[:, base]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, j_(t)] = R[:, base] @ about(X_, k * a)
        q = Q(h); w = np.broadcast_to(close.get(s, 0.), n)
        for i, nm in enumerate(NM):
            if nm.startswith(f'{B}{s} ') and i in TURN: R[:, i] = q @ rv(np.outer(w, TURN[i])) @ BR[i]
        R[:, BLJ[s]] = q @ BR[BLJ[s]]
    pe = Q(0); a = np.einsum('nji,nj->ni', pe, -(R[:, j_('R Thigh')][:, :, 0])); up = np.arctan2(-a[:, 1], -a[:, 2]); up = np.where(up < -1.5, 0, up); w = -.75 * np.maximum(0, up - .30); R[:, ix['Pouch']] = pe @ about(X_, w); return R
def wield(R, s, b, lo=-.60, hi=.34):
    """A dagger hand from its forearm and the wanted blade direction b: the forearm rolls, the wrist only tips the blade towards the fingers (34 degrees) or back (20)."""
    f, h = j_(f'{s} Forearm'), j_(f'{s} Hand'); e = R[:, f][:, :, 0]; k = (b * e).sum(1); pr = unit(b - k[:, None] * e); a = np.arcsin(soft(k, lo, hi))[:, None]; y = np.cos(a) * pr + np.sin(a) * e; x = np.cos(a) * e - np.sin(a) * pr; R[:, h] = np.stack([x, y, np.cross(x, y)], -1); return R
def hang(R, sides='LR'):
    """Hands at rest: as they hang on the forearm in the stand."""
    for s in sides: f, h = j_(f'{s} Forearm'), j_(f'{s} Hand'); R[:, h] = R[:, f] @ BR[f].T @ BR[h]
    return R
def blend(R, root, R0, r0, w):
    for k in range(R.shape[1]): a = Ro.from_matrix(R[:, k]); b = Ro.from_matrix(np.repeat(R0[k][None], len(R), 0)); R[:, k] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
ARM = {s: [j_(f'{s} {x}') for x in ('Clavicle', 'UpperArm', 'Forearm')] for s in 'LR'}; CHEST = j_('Spine3')
def arms(R, share, base=0.):
    """Gait arms: our own hanging arms on the chest plus a share of the donor's swing about its mean; base: how far the mean itself goes to the donor's (bent elbows of a run)."""
    C = R[:, CHEST] @ BR[CHEST].T
    for s in 'LR':
        for i in ARM[s]:
            rel = Ro.from_matrix(C.transpose(0, 2, 1) @ R[:, i]); m = rel[:-1].mean(); own = Ro.from_matrix(BR[i]); mid = own * Ro.from_rotvec((own.inv() * m).as_rotvec() * base); R[:, i] = C @ (Ro.from_rotvec((rel * m.inv()).as_rotvec() * share) * mid).as_matrix()
    return R
SOLE = np.char.startswith(PT, 'Boot.') & (W[:, [j_(f'{s} {x}') for s in 'LR' for x in ('Foot', 'Toe0')]].sum(1) > .9); FEET = plant.Planter(g, fk); FL, FR = (Bp[j_('L Toe0')][0], Bp[j_('L Toe0')][1], 0.), (Bp[j_('R Toe0')][0], Bp[j_('R Toe0')][1], 0.); print('soles low in the stand mm', round(1000 * V[SOLE][:, 2].min(), 1)); S0, s0 = BR.copy(), Bp[0].copy()
CL, INFO = {}, {}; ONLY = sys.argv[1:]; wanted = lambda n: not ONLY or n in ONLY; OUT = P / 'work/body_clips.npz'
if ONLY: CL.update({k: v for k, v in np.load(OUT).items()})
def put(name, R, root, dur, close={}, show={}, feet=None, stride=0., push=(0., 6), loop=False):
    """feet: {'L': [(from s, to s, place[, step height])]}; show: {'R': (from s, to s)} when a dagger is seen."""
    n = len(R); fps = (n - 1) / dur
    if feet:
        plan = {k: [(round(c[0] * fps), min(round(c[1] * fps), n - 1) if not stride else round(c[1] * fps), *c[2:]) for c in L] for k, L in feet.items()}; R, root = FEET.apply(name, R, root, plan, stride / (n - 1) if stride else 0., push=push, fade=12 if name == 'Walk2' else plant.FADE, **(dict(swing=.10, tip=.35, land=.6) if name == 'Walk2' else {}))
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)
    R = fill(R, close); p = fk(R, root); S = np.ones((n, NJ)); t = np.linspace(0, dur, n)
    for s in 'LR': a, b = show.get(s, (9, 9)); S[:, BLJ[s]] = np.where((t >= a - 1e-6) & (t < b - 1e-6), 1, .001)
    CL.update({name + '|R': R, name + '|p': p, name + '|S': S, name + '|s': np.array(dur)}); z = skin(R, p, ~np.isin(PT, ('Cloak', 'Hood', 'Dagger.L', 'Dagger.R')))[..., 2]; INFO[name] = dict(frames=n, s=dur, low_mm=(round(1000 * z.min()), round(1000 * z.min(1).max())), pelvis_z=(p[:, 0, 2].min().round(3), p[:, 0, 2].max().round(3)))
ev = lambda t, x: gaussian_filter1d(np.interp(t, *zip(*x)), .03 / (t[1] - t[0]), mode='nearest')
def hips(R, root, t, dz=None, dx=None, dy=None, yaw=None, lean=None):
    """Our own work of the hips on top of the donor's: down, sideways, along (-y is forwards), turn (left is positive), trunk forwards."""
    if yaw: y = ev(t, yaw); R[:, 0] = about(Z_, y) @ R[:, 0]; [R.__setitem__((slice(None), j_(n)), about(Z_, y * k) @ R[:, j_(n)]) for n, k in (('Spine', .8), ('Spine1', .55), ('Spine2', .3), ('L Thigh', .5), ('R Thigh', .5), ('L Calf', .3), ('R Calf', .3))]
    if lean:
        a = ev(t, lean)
        for n, k in (('Pelvis', .35), ('Spine', .5), ('Spine1', .7), ('Spine2', .85), ('Spine3', 1), ('Neck', .8), ('Head', .3)): R[:, j_(n)] = about(X_, a * k) @ R[:, j_(n)]
        for s in 'LR':
            for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand'): R[:, j_(f'{s} {x}')] = about(X_, a) @ R[:, j_(f'{s} {x}')]
    root = root.copy()
    for k, (x, sg) in enumerate(((dx, 1), (dy, 1), (dz, -1))):
        if x: root[:, k] += sg * ev(t, x)
    return R, root
def blades(name, dur, fps, warp, sig=.012):
    R, _, _ = donor(name, dur, fps, warp); return {s: unit(gaussian_filter1d(R[:, dn.index(k)][:, :, 1], sig * fps, axis=0, mode='nearest')) for s, k in (('R', 'Ybasesword'), ('L', 'Ybasedagger'))}
# --- standing: the sprite's pose, breathing
if wanted('Standing'):
    T = 3.0; n = 91; t = np.linspace(0, T, n); w = 2 * math.pi * t / T; br, b2 = np.sin(w), np.sin(w + .9); R = np.repeat(BR[None], n, 0); root = np.repeat(Bp[0][None], n, 0); root[:, 2] -= .004 + .0025 * b2; root[:, 0] += .004 * np.sin(w - .6)
    for nm, k in (('Spine1', .3), ('Spine2', .7), ('Spine3', 1), ('Neck', .4)): R[:, j_(nm)] = about(X_, -.012 * k * br) @ R[:, j_(nm)]
    R[:, j_('Head')] = about(Z_, .02 * np.sin(w + 2)) @ about(X_, .006 * br) @ R[:, j_('Head')]
    for s, k in (('L', 1), ('R', -1)):
        a = about((0, -1., 0), .014 * k * br); R[:, j_(f'{s} Clavicle')] = a @ R[:, j_(f'{s} Clavicle')]; q = about(X_, .010 * np.sin(w + .5 + .4 * k)) @ about((0, -1., 0), .006 * k * b2)
        for x, f in (('UpperArm', 1), ('Forearm', 1.6)): R[:, j_(f'{s} {x}')] = (q if f == 1 else q @ q) @ R[:, j_(f'{s} {x}')]
    put('Standing', hang(R), root, T, feet=dict(L=[(0, T, FL)], R=[(0, T, FR)]))
def gait(name, dur, stride, con, share, base, lean=0., push=(0., 3), spread=0., dz=0., out=0., sway=0.):
    if not wanted(name): return
    n = 33; R, p, t = donor(name, (n - 1) / 30, 30); R[-1], p[-1] = R[0], p[0]; R, root = body(R, p); R = arms(R, share, base); root[:, 2] -= dz
    if lean: R, root = hips(R, root, t, lean=[(0, lean), (9, lean)])
    for s, k in (('L', 1), ('R', -1)):
        for x in ('Thigh', 'Calf'): R[:, j_(f'{s} {x}')] = rv(np.array([0, -k * math.radians(spread), 0])) @ R[:, j_(f'{s} {x}')]
        if out:                                            # elbows a little off the body: the cloak lies over them
            for x in ('UpperArm', 'Forearm', 'Hand'): R[:, j_(f'{s} {x}')] = rv(np.array([0, -k * out, 0])) @ R[:, j_(f'{s} {x}')]
    root[:, :2] -= root[:-1, :2].mean(0) - s0[:2]; z = skin(R, fk(R, root), SOLE)[..., 2].min(1); z = gaussian_filter1d(z[:-1], 1.2, mode='wrap'); root[:, 2] -= (z if name == 'Walk2' else np.full(n - 1, np.percentile(z, 6)))[np.r_[0:n - 1, 0]]
    a, b = con['L']; root[:, 0] += sway * np.cos(2 * math.pi * (t / dur - (a + b) / 2)); CL[name + '|v'] = np.array(stride / dur)      # his weight goes over the standing foot; |v: the ground's speed, for the wind in the cloak
    R[-1], root[-1] = R[0], root[0]; put(name, hang(R), root, dur, feet={k: [(a * dur, b * dur, None)] for k, (a, b) in con.items()}, stride=stride, push=push)
gait('Walk2', .78, 1.54, dict(L=(.72, 1.22), R=(.22, .72)), .50, .12, push=(12., 6), spread=1.5, out=.04, sway=.018)
gait('Jog', .54, 2.45, dict(L=(.32, .54), R=(.82, 1.04)), .8, .75, push=(8., 3), spread=1.0, out=.04, sway=.014); gait('Running', .46, 3.05, dict(L=(.35, .51), R=(.85, 1.01)), .85, .85, push=(8., 3), spread=1.0, out=.05, sway=.014)
def ease(R, root, t, ein, eout, out=True): e = 1 - ss(0, ein, t); e = np.maximum(e, ss(t[-1] - eout, t[-1], t)) if out else e; return blend(fill(R), root, S0, s0, e)
def once(name, dur, warp, blow=None, fists={}, show={}, feet=None, ein=.12, eout=.2, fps=60, wide={}, tip=(-.60, .34), **hp):
    if not wanted(name): return
    R, p, t = donor(name, dur, fps, warp); R, root = body(R, p); b = blades(name, dur, fps, warp) if fists else None; hang(R); close = {}
    for s, (a0, a1, b0, b1) in fists.items(): close[s] = ss(a0, a1, t) * (1 - ss(b0, b1, t)); keep = R[:, j_(f'{s} Hand')].copy(); wield(R, s, b[s], *tip); q = Ro.from_matrix(keep); R[:, j_(f'{s} Hand')] = (q * Ro.from_rotvec((q.inv() * Ro.from_matrix(R[:, j_(f'{s} Hand')])).as_rotvec() * close[s][:, None])).as_matrix()
    for s, x in wide.items():                              # the elbow a little off the body, where the donor's slimmer hips let the arm pass
        a = ev(t, x) * (1 if s == 'L' else -1); R[:, [j_(f'{s} {n}') for n in ('UpperArm', 'Forearm', 'Hand')]] = np.einsum('nab,njbc->njac', about((0, -1., 0), a), R[:, [j_(f'{s} {n}') for n in ('UpperArm', 'Forearm', 'Hand')]])
    R, root = hips(R, root, t, **hp); R, root = ease(R, root, t, ein, eout); put(name, R, root, dur, close, show, feet)
# both blades: the right cuts out to his right, the left follows across; he lunges onto the left foot and the hips turn with each cut. Contact 0.375 s
once('Attack', .80, [(0, 0), (.10, .08), (.18, .15), (.275, .235), (.375, .325), (.47, .41), (.80, .733)], fists=dict(R=(0, .06, .68, .79), L=(0, .06, .68, .79)), show=dict(R=(.05, .74), L=(.05, .74)), ein=.13, eout=.22,
     feet=dict(L=[(0, .03, FL, .055), (.20, .50, (FL[0] + .09, FL[1] - .29, .10)), (.50, .50, (FL[0] + .09, FL[1] - .29, .10), .045), (.68, .80, FL)], R=[(0, .10, FR), (.10, .56, (FR[0], FR[1], -.10)), (.62, .80, FR)]),
     dz=[(0, 0), (.12, .035), (.25, .065), (.40, .090), (.55, .055), (.80, 0)], dy=[(0, 0), (.10, .015), (.25, -.12), (.40, -.19), (.52, -.14), (.75, 0), (.80, 0)], dx=[(0, 0), (.25, .03), (.40, .035), (.75, 0), (.80, 0)], yaw=[(0, 0), (.14, .26), (.27, -.12), (.40, -.36), (.52, -.26), (.76, 0), (.80, 0)], lean=[(0, 0), (.2, -.10), (.5, -.12), (.8, 0)])
# overhead stab with the right hand, off the left foot
once('Attack2', .74, [(0, 0), (.09, .08), (.18, .145), (.28, .21), (.375, .285), (.47, .36), (.74, .6)], fists=dict(R=(0, .06, .60, .73), L=(0, .06, .60, .73)), show=dict(R=(.05, .68), L=(.05, .68)), ein=.12, eout=.22,
     feet=dict(L=[(0, .08, FL, .06), (.27, .48, (FL[0] + .01, FL[1] - .28, .0)), (.48, .48, (FL[0] + .01, FL[1] - .28, .0), .045), (.64, .74, FL)], R=[(0, .74, FR)]),
     dz=[(0, 0), (.15, .01), (.38, .075), (.5, .05), (.74, 0)], dy=[(0, 0), (.15, .03), (.38, -.19), (.50, -.13), (.70, 0), (.74, 0)], yaw=[(0, 0), (.16, -.28), (.38, .26), (.5, .18), (.70, 0), (.74, 0)])
# the left hand throws; weight goes from the left foot onto the right one, which steps out. Release 0.417 s
once('AttackRanged', .80, [(0, 0), (.20, .19), (.32, .30), (.417, .395), (.52, .49), (.80, .733)], fists=dict(R=(0, .06, .68, .79), L=(.08, .17, .405, .47)), wide=dict(L=[(0, 0), (.06, .14), (.14, .25), (.22, .17), (.32, 0), (.80, 0)]), show=dict(R=(.05, .74), L=(.17, .417)), ein=.14, eout=.24,
     feet=dict(R=[(0, .16, FR, .055), (.36, .56, (FR[0] + .01, FR[1] - .27, 0.)), (.56, .56, (FR[0] + .01, FR[1] - .27, 0.), .045), (.71, .80, FR)], L=[(0, .80, FL)]),
     dz=[(0, 0), (.25, .02), (.42, .055), (.80, 0)], dy=[(0, 0), (.24, .05), (.42, -.15), (.55, -.11), (.76, 0), (.80, 0)], yaw=[(0, 0), (.27, .34), (.43, -.30), (.55, -.24), (.76, 0), (.80, 0)])
# thrown back by the blow: the right leg comes off the floor and catches him behind, hands up before the chest
once('Hit', .76, [(0, 0), (.06, .10), (.17, .25), (.26, .32), (.40, .43), (.76, .733)], ein=.08, eout=.30,
     feet=dict(L=[(0, .76, FL)], R=[(0, .02, FR, .11), (.23, .42, (FR[0] - .03, FR[1] + .20, -.12)), (.42, .42, (FR[0] - .03, FR[1] + .20, -.12), .05), (.62, .76, FR)]), dz=[(0, 0), (.10, .02), (.26, .075), (.45, .05), (.76, 0)], dy=[(0, 0), (.07, .03), (.24, .13), (.42, .11), (.70, 0), (.76, 0)], yaw=[(0, 0), (.16, -.22), (.42, -.12), (.76, 0)], lean=[(0, 0), (.10, .05), (.24, .14), (.45, .10), (.76, 0)])
if wanted('Fidget'):
    R, p, t = donor('Fidget', 3.0, 30); R, root = body(R, p); C = R[:, CHEST] @ BR[CHEST].T; D = d['Standing|R'][0]; Dc = D[DI('Spine3')] @ BR[CHEST].T
    for s in 'LR':
        for i in ARM[s]: k = DJ[i]; rel = C.transpose(0, 2, 1) @ R[:, i]; mv = Ro.from_rotvec((Ro.from_matrix(rel) * Ro.from_matrix(Dc.T @ D[k]).inv()).as_rotvec() * .42); R[:, i] = C @ (mv * Ro.from_matrix(BR[i])).as_matrix()
    R, root = ease(hang(R), root, t, .35, .45); put('Fidget', R, root, 3.0, feet=dict(L=[(0, 3, FL)], R=[(0, 3, FR)]))
if wanted('Death'):
    import corpse
    dur = 1.25; R, p, t = donor('Death', dur, 30, [(0, 0), (.20, .22), (.50, .55), (.70, .75), (dur, 1.3)]); R, root = body(R, p); hang(R); R, root = ease(R, root, t, .14, 0, False); low = lambda R, root: skin(R, fk(fill(R.copy()), root), ~np.isin(PT, ('Cloak', 'Dagger.L', 'Dagger.R')))[..., 2].min(1)
    z = low(R, root); root[:, 2] -= gaussian_filter1d(np.minimum(z - .003, 0), 1.0); root[:, 2] -= np.maximum(low(R, root), 0) * ss(.45, .62, t); A0 = R.copy(); E, e0 = corpse.lie(g, fk, FEET, R[round(.80 / dur * (len(t) - 1))], root[round(.80 / dur * (len(t) - 1))], fill); u = ss(.55, .98, t); R, root = blend(R, root, E, e0, u)
    for s in 'LR':                                         # the arms joint by joint: turned as wholes they would fold through chest and face
        for a, b in zip(('Spine3',) + tuple(f'{s} {x}' for x in ('Clavicle', 'UpperArm', 'Forearm')), [f'{s} {x}' for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]): a, b = j_(a), j_(b); q0 = Ro.from_matrix(A0[:, a].transpose(0, 2, 1) @ A0[:, b]); q1 = Ro.from_matrix(np.repeat((E[a].T @ E[b])[None], len(t), 0)); R[:, b] = R[:, a] @ (q0 * Ro.from_rotvec((q0.inv() * q1).as_rotvec() * u[:, None])).as_matrix()
    z = low(R, root); up = np.maximum(0, .0015 - z); up = np.maximum(gaussian_filter1d(maximum_filter1d(up, 3), 1.0), up); up[-6:] = 0; root[:, 2] += up; print('death lifted mm', (up * 1000).round().astype(int).tolist()); put('Death', R, root, dur)
    for k in 'RpS': CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 11, 0)
    CL['Dead|s'] = np.array(1.0)
np.savez_compressed(OUT, **CL); [print(k, v) for k, v in INFO.items()]; print('feet', {k: v for k, v in FEET.log.items() if 'mm' in str(k[-1])})
