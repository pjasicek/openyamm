"""Donor clip (work/donor/<key>.npz) -> world matrices of the stick skeleton (proxy.py). Trunk and head: turns of the donor's bones; limbs: directions; feet: two-bone reach to the
donor's ankle, so planted feet stay planted; right hand: finger direction and blade direction. take(key, clip, t0, t1) -> dict(R, p, tip, ...)"""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import proxy as X, footline
from proxy import IX, POS, PA, NAMES, LEN, ANK, basis, u
FAM = json.loads((P / 'work/donors.json').read_text()); Zc = {}
def nm(fam, S):
    if fam == 'bip': c = S[0]; return dict(cl=f'Bip01 {c} Clavicle', ua=f'Bip01 {c} UpperArm', fa=f'Bip01 {c} Forearm', ha=f'Bip01 {c} Hand', th=f'Bip01 {c} Thigh', ca=f'Bip01 {c} Calf', fo=f'Bip01 {c} Foot', to=(f'Bip01 {c} Toe0', f'Bip01 {c} Toe31'))
    if fam == 'hs': c = S[0]; return dict(cl=f'B_{c}_Clavicle', ua=f'B_{c}_UpperArm', fa=f'B_{c}_Forearm', ha=f'B_{c}_Hand', th=f'B_{c}_Thigh', ca=f'B_{c}_Calf', fo=f'B_{c}_Foot', to=(f'B_{c}_Toe0',), fi=(f'B_{c}_Finger2', f'B_{c}_Finger4', f'B_{c}_Finger1'))
    m = 'mixamorig:' + S; return dict(cl=m + 'Shoulder', ua=m + 'Arm', fa=m + 'ForeArm', ha=m + 'Hand', th=m + 'UpLeg', ca=m + 'Leg', fo=m + 'Foot', to=(m + 'ToeBase',), fi=(m + 'HandMiddle1', m + 'HandPinky1', m + 'HandIndex1'))
TR = dict(bip=(('Bip01 Pelvis', 'Scene Root'), ('Bip01 Spine3', 'Bip01 Spine2'), ('Bip01 Neck',), ('Bip01 Head',)), hs=(('B_Pelvis',), ('B_Spine2',), ('B_Neck',), ('B_Head',)), mixamo=(('mixamorig:Hips',), ('mixamorig:Spine2',), ('mixamorig:Neck',), ('mixamorig:Head',)))
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def orth(R): U, _, Vt = np.linalg.svd(R); return U @ Vt
def mix(A, B, t):
    from scipy.spatial.transform import Rotation as Ro
    return A @ Ro.from_rotvec(Ro.from_matrix(np.swapaxes(A, -1, -2) @ B).as_rotvec() * t).as_matrix()
def Ro_(R): return float(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
def frames(d, h):                                        # (n,3),(n,3) -> basis per frame
    d = nz(d); h = nz(h - d * (d * h).sum(-1, keepdims=True)); return np.stack([d, h, np.cross(d, h)], -1)
def hinge(a, b, ref):                                   # bend axis of a joint; keeps the last good one while the limb is nearly straight
    h = np.cross(nz(a), nz(b)); g = np.linalg.norm(h, axis=1); w = np.clip((g - .08) / .12, 0, 1)[:, None]; ref = nz(ref); h = np.where((h * ref).sum(1, keepdims=True) < 0, h if False else h, h); return nz(nz(h) * w + ref * (1 - w))
def load(key):
    if key not in Zc: z = np.load(P / f'work/donor/{key}.npz'); Zc[key] = ({k: z[k] for k in z.files}, {str(n): i for i, n in enumerate(z['names'])})
    return Zc[key]
def donor(key, clip, t0=0., t1=None, rate=1., times=None):
    z, ix = load(key); fam = FAM[key]['fam']; R, p = z[clip + '|R'], z[clip + '|p']; n = len(R); a, b = t0 * 30, (n - 1 if t1 is None else min(n - 1, t1 * 30)); s = np.linspace(a, b, round((b - a) / rate) + 1) if times is None else np.clip(np.asarray(times, float) * 30, 0, n - 1); i = np.minimum(s.astype(int), n - 2 if n > 1 else 0); w = s - i; j = np.minimum(i + 1, n - 1)
    pick = lambda names: next(ix[q] for q in names if q in ix); pos = lambda q: p[i, q] * (1 - w)[:, None] + p[j, q] * w[:, None]; rot = lambda q: orth(R[i, q] * (1 - w)[:, None, None] + R[j, q] * w[:, None, None]); D = dict(fam=fam)
    for k, q in zip(('pel', 'che', 'nec', 'hea'), TR[fam]):
        q = pick(q); r = rot(q)
        if fam == 'bip' and NAMES_(z, q) != 'Scene Root': D[k] = np.stack([r[..., 1], -r[..., 2], -r[..., 0]], -1)      # Biped bones: x down the body, y to his left, z forward
        elif fam == 'bip': D[k] = np.stack([-r[..., 0], r[..., 2], r[..., 1]], -1)                                      # the one donor without a pelvis bone: x to his right, y up, z back
        else: D[k] = r @ z['bind_R'][q].T

    for S in ('Left', 'Right'):
        q = nm(fam, S)
        for k in ('cl', 'ua', 'fa', 'ha', 'th', 'ca', 'fo'): D[k + S[0]] = pos(ix[q[k]])
        D['to' + S[0]] = pos(pick(q['to'])); h = rot(ix[q['ha']])
        if fam == 'bip': D['fd' + S[0]], D['bl' + S[0]] = -h[..., 0], h[..., 1] * (1 if S == 'Right' else -1)
        else: f, l, x = (pos(ix[k]) for k in q['fi']); D['fd' + S[0]] = nz(f - D['ha' + S[0]]); D['bl' + S[0]] = nz(x - l)
        D['cl0' + S[0]] = z['bind_p'][ix[q['ua']]] - z['bind_p'][ix[q['cl']]]
    if fam == 'bip' and 'Bip01 Pelvis' not in ix: x = nz(D['thL'] - D['thR']); up = pos(ix['Bip01 Spine1']) - (D['thL'] + D['thR']) / 2; up = nz(up - x * (up * x).sum(1, keepdims=True)); D['pel'] = np.stack([x, np.cross(up, x), up], -1)     # that donor's pelvis from the hip line and the low back
    if key == 'ins': r = rot(ix['Sword']); D['blR'], D['edR'] = r[..., 1], -r[..., 2]
    st = next((c for c in ('stand', 'Standing', clip) if c + '|p' in z), clip); D['leg'] = np.mean([np.linalg.norm(z['bind_p'][ix[nm(fam, S)[x]]] - z['bind_p'][ix[nm(fam, S)[y]]]) for S in ('Left', 'Right') for x, y in (('th', 'ca'), ('ca', 'fo'))]) * 2
    q = [ix[nm(fam, S)['fo']] for S in ('Left', 'Right')]; t = [pick(nm(fam, S)['to']) for S in ('Left', 'Right')]; fl = (lambda c: float(z[c + '|p'][:, t, 2].min())) ; D['flat'] = float(z['bind_p'][q, 2].mean()) if fam != 'bip' else float(np.percentile(z[st + '|p'][:, q, 2], 10)) + (fl(clip) - fl(st) if clip.lower() in ('walk', 'run') else 0); d = z[st + '|p'][:, t] - z[st + '|p'][:, q]; D['pit'] = float(np.median(np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])))); D['hipw'] = np.linalg.norm(z['bind_p'][ix[nm(fam, 'Left')['th']]] - z['bind_p'][ix[nm(fam, 'Right')['th']]]) / 2; return D
def NAMES_(z, q): return str(z['names'][q])
BD = {}                                                  # bind frames of the stick skeleton's limbs
for S, s in (('Left', 1), ('Right', -1)):
    a, e, w = (POS[IX[S + k]] for k in ('Arm', 'ForeArm', 'Hand')); h = u(np.cross(e - a, w - e)); BD['ua' + S[0]], BD['fa' + S[0]] = basis(e - a, h), basis(w - e, h); BD['ha' + S[0]] = basis(X.FA0(s), X.BLADE0(s)) if s > 0 else basis(X.SE, X.SB)       # right: edge and blade of the cutlass, which lies slanting in the hand
    a, e, w = (POS[IX[S + k]] for k in ('UpLeg', 'Leg', 'Foot')); h = u(np.cross(e - a, w - e)); BD['th' + S[0]], BD['ca' + S[0]] = basis(e - a, h), basis(w - e, h); t = POS[IX[S + 'ToeBase']] - w; BD['fo' + S[0]] = basis(t * [1, 1, 0], np.array([0, 0, 1.]))
def solve(D):
    n = len(D['pel']); J = len(NAMES); R = np.zeros((n, J, 3, 3)); p = np.zeros((n, J, 3)); rel = lambda a, b: POS[IX[a]] - POS[IX[b]]; at = lambda par, o: np.einsum('fab,b->fa', R[:, IX[par]], o) + p[:, IX[par]]; k = (LEN['thigh'] + LEN['shin']) / D['leg']
    ank = {c: np.c_[D['fo' + c][:, :2] * k, (D['fo' + c][:, 2] - D['flat']) * k + ANK] for c in 'LR'}; hm = (D['thL'] + D['thR']) / 2; hip = np.c_[hm[:, :2] * k, (hm[:, 2] - D['flat']) * k + ANK]
    for c, s in (('L', 1), ('R', -1)): lat = nz((D['thL'] - D['thR']) * [1, 1, 0]).mean(0); ank[c] = ank[c] + lat / (np.linalg.norm(lat) + 1e-9) * s * (X.HIPW - D['hipw'] * k)
    if 'ankles' in D: ank = {c: ank[c] + D['ankles'][c] for c in 'LR'}
    R[:, IX['Hips']] = D['pel']; mid = (POS[IX['LeftUpLeg']] + POS[IX['RightUpLeg']]) / 2 - POS[IX['Hips']]; p[:, IX['Hips']] = hip - np.einsum('fab,b->fa', D['pel'], mid)
    for q, t in (('Spine', .34), ('Spine1', .67), ('Spine2', 1.)): R[:, IX[q]] = mix(D['pel'], D['che'], t); p[:, IX[q]] = at(NAMES[PA[IX[q]]], rel(q, NAMES[PA[IX[q]]]))
    R[:, IX['Neck']] = mix(D['che'], D['hea'], .5); R[:, IX['Head']] = D['hea']; R[:, IX['Jaw']] = D['hea'] if 'jaw' not in D else np.einsum('fab,fbc->fac', D['hea'], jaw_(D['jaw']))      # jaw: degrees open
    for q in ('Neck', 'Head', 'Jaw'): p[:, IX[q]] = at(NAMES[PA[IX[q]]], rel(q, NAMES[PA[IX[q]]]))
    for S, s in (('Left', 1), ('Right', -1)):
        c = S[0]; d = np.einsum('fba,fb->fa', D['che'], nz(D['ua' + c] - D['cl' + c])); r0 = u(D['cl0' + c]) if D['fam'] != 'bip' else u([s, 0, -.12]); q = np.array([aim(r0, x) for x in d]); q = mix(np.broadcast_to(np.eye(3), q.shape), q, 1. if D['fam'] == 'own' else .8); i = IX[S + 'Shoulder']; R[:, i] = D['che'] @ q; p[:, i] = at('Spine2', rel(S + 'Shoulder', 'Spine2'))
        i = IX[S + 'Arm']; p[:, i] = at(S + 'Shoulder', rel(S + 'Arm', S + 'Shoulder')); a, b = D['fa' + c] - D['ua' + c], D['ha' + c] - D['fa' + c]; h = hinge(a, b, np.einsum('fab,b->fa', D['che'], [-1., 0, 0.] if True else 0)); R[:, i] = frames(a, h) @ BD['ua' + c].T
        i = IX[S + 'ForeArm']; p[:, i] = at(S + 'Arm', rel(S + 'ForeArm', S + 'Arm')); R[:, i] = frames(b, h) @ BD['fa' + c].T; i = IX[S + 'Hand']; p[:, i] = at(S + 'ForeArm', rel(S + 'Hand', S + 'ForeArm'))
        bl = nz(D['bl' + c]); fd = D['fd' + c] if not (c == 'R' and 'edR' in D) else D['edR']; fd = nz(fd - bl * (fd * bl).sum(1, keepdims=True)); R[:, i] = np.stack([fd, bl, np.cross(fd, bl)], -1) @ BD['ha' + c].T
        i = IX[S + 'UpLeg']; p[:, i] = at('Hips', rel(S + 'UpLeg', 'Hips')); v = ank[c] - p[:, i]; L = np.linalg.norm(v, axis=1); A, C = LEN['thigh'], LEN['shin']; m = np.clip(L, .1, (A + C) * .9985); v = nz(v); ank[c] = p[:, i] + v * m[:, None]
        dn = nz(D['fo' + c] - D['th' + c]); kn = D['ca' + c] - D['th' + c]; kn = kn - dn * (kn * dn).sum(1, keepdims=True); toe = nz((D['to' + c] - D['fo' + c]) * [1, 1, .2]); g = np.clip(np.linalg.norm(kn, axis=1) / D['leg'] / .04, 0, 1)[:, None]; pol = nz(kn) * g + toe * (1 - g) * .5; pol = nz(pol - v * (pol * v).sum(1, keepdims=True)); ca = (A * A + m * m - C * C) / (2 * A * m); sa = np.sqrt(np.clip(1 - ca * ca, 0, 1)); K = p[:, i] + v * (A * ca)[:, None] + pol * (A * sa)[:, None]
        h = np.cross(pol, v) * -1; h = np.cross(K - p[:, i], ank[c] - K); h = np.where(np.linalg.norm(h, axis=1, keepdims=True) > 1e-4, nz(h), nz(np.cross(pol, v))); R[:, i] = frames(K - p[:, i], h) @ BD['th' + c].T; i = IX[S + 'Leg']; p[:, i] = K; R[:, i] = frames(ank[c] - K, h) @ BD['ca' + c].T; i = IX[S + 'Foot']; p[:, i] = ank[c]
        t = D['to' + c] - D['fo' + c]; pit = np.arctan2(t[:, 2], np.hypot(t[:, 0], t[:, 1])) - D['pit']; fw = nz(t * [1, 1, 0]); d = fw * np.cos(pit)[:, None] + np.array([0, 0, 1.]) * np.sin(pit)[:, None]; up = np.array([0, 0, 1.]) * np.cos(pit)[:, None] - fw * np.sin(pit)[:, None]; R[:, i] = frames(d, up) @ BD['fo' + c].T
        j = IX[S + 'ToeBase']; p[:, j] = at(S + 'Foot', rel(S + 'ToeBase', S + 'Foot')); bend = np.clip(-pit, 0, .8); low = p[:, j, 2] < .035; pt = np.where(low, pit + bend, pit); d = fw * np.cos(pt)[:, None] + np.array([0, 0, 1.]) * np.sin(pt)[:, None]; up = np.array([0, 0, 1.]) * np.cos(pt)[:, None] - fw * np.sin(pt)[:, None]; R[:, j] = frames(d, up) @ BD['fo' + c].T
        if 'fR' + c in D: i = IX[S + 'Foot']; R[:, i], R[:, j] = D['fR' + c], D['tR' + c]; p[:, j] = footline.toepos(c, p[:, i], R[:, i], R[:, j])      # attitude given (gaits, attack)
    for S in ('Left', 'Right'):                         # a foot that tips over onto its outer edge: degrees about its own long axis
        if 'roll' + S[0] in D: from scipy.spatial.transform import Rotation as Ro; t = D['to' + S[0]] - D['fo' + S[0]]; r = Ro.from_rotvec(nz(t * [1, 1, 0]) * np.radians(D['roll' + S[0]])[:, None]).as_matrix(); i, j = IX[S + 'Foot'], IX[S + 'ToeBase']; R[:, i], R[:, j] = r @ R[:, i], r @ R[:, j]; p[:, j] = at(S + 'Foot', rel(S + 'ToeBase', S + 'Foot'))
    i = IX['Sword']; p[:, i] = at('RightHand', rel('Sword', 'RightHand')); R[:, i] = R[:, IX['RightHand']] @ SW0
    return dict(R=R, p=p, tip=p[:, i] + R[:, i, :, 1] * .604 + R[:, i, :, 2] * .063)
def jaw_(d): from scipy.spatial.transform import Rotation as Ro; return Ro.from_euler('x', np.asarray(d, float), degrees=True).as_matrix()
def aim(a, b):
    v, c = np.cross(a, b), a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
_b, _e = X.SB, X.SE; SW0 = np.stack([np.cross(_b, -_e), _b, -_e], 1)                       # sword frame in the bind pose: y blade, -z edge
def bind(): R = np.repeat(np.eye(3)[None], len(NAMES), 0); R[IX['Sword']] = SW0; return R
def take(key, clip, t0=0., t1=None, rate=1.): return solve(donor(key, clip, t0, t1, rate))
