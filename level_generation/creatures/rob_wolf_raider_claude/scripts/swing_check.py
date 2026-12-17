"""Offline check of a solved AttackMelee (clips npz) on the dump: tip path and speed (blow time), per-bone rotation
step (deg per 1/48 s) and angular acceleration of the right arm, the blade against the forearm, wrist angles, hand
travel, nearest rider (not the right arm) and wolf to the blade; and the blade-tip trace image: the tip's path
(coloured by time, dots every frame) over the rider at one frame, front / right / quarter views.
Usage: python3 swing_check.py <clips npz> [--trace <out png> <frame>] [--json <out json>]"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402
import softrender as SR  # noqa: E402
import rider_clips_solve as S  # noqa: E402  (module state only; its __main__ does not run)

R = S.R
I = R.i
A = sys.argv[1:]
C = np.load(A[0], allow_pickle=True)
clip = 'AttackMelee'
nf = R.nframes(clip)
fps = R.fps
RFU = np.diag([-1.0, -1.0, 1.0])
names = np.array(R.names)
dom = names[R.W.argmax(1)]
rarm = np.char.startswith(dom.astype(str), 'B_R_UpperArm') | np.char.startswith(dom.astype(str), 'B_R_Forearm') | \
    np.char.startswith(dom.astype(str), 'B_R_Hand') | np.char.startswith(dom.astype(str), 'B_R_Finger')
OTHER = np.nonzero((R.group == 3) & ~rarm)[0]
# the scimitar as the engine places it: its glTF vertices in the Sword node frame (= the dump bone frame)
sys.path.insert(0, str(HERE.parents[1] / "claude_shared" / "gates"))
import run_gates as GT  # noqa: E402
_pm = [m for m in GT.load_meshes(GT.Glb(HERE.parent / "export" / "check" / "rider_scimitar_tex_v1.glb"))
       if "/colour0" in m.label][0]
PV = GT.transform(np.linalg.inv(GT.C), _pm.rest)
TIP_NODE = np.array([-0.4032, 2.48, 0.0])


def pose(f):
    basis = R.carry.copy()
    basis[R.rider] = C['basis_' + clip][f]
    wolf = R.wolf_pose(clip, f)
    return wolf, R.fk(wolf, basis)


Ps = [pose(f) for f in range(nf)]
tips, hands, rows = [], [], []
for f, (wolf, P) in enumerate(Ps):
    Rf = P[I('B_Rider')][:3, :3] @ R.rest[I('B_Rider')][:3, :3].T
    Sh = P[I('B_R_UpperArm')][:3, 3]
    M = P[I('Sword')]
    tip = M[:3, :3] @ TIP_NODE + M[:3, 3]
    tips.append(RFU @ Rf.T @ (tip - Sh))
    hands.append(RFU @ Rf.T @ (P[I('B_R_Hand')][:3, 3] - Sh))
    fa = P[I('B_R_Hand')][:3, 3] - P[I('B_R_Forearm')][:3, 3]
    bl = M[:3, :3][:, 1]
    ang = float(np.degrees(np.arccos(np.clip(fa @ bl / np.linalg.norm(fa), -1, 1))))
    wa, wt = S.wrist_angles(P, 'R')
    ur, fr = S.gate_rolls(P, P[I('B_R_UpperArm')][:3, :3], P[I('B_R_Forearm')][:3, :3])
    pts = (M[:3, :3] @ PV.T).T + M[:3, 3]
    V = R.skin(P, OTHER)
    dq, jq = cKDTree(V).query(pts)
    d_rider = float(dq.min())
    near = str(dom[OTHER[jq[int(dq.argmin())]]]) + "@" + str(np.round(PV[int(dq.argmin())], 2).tolist())
    d_wolf = float(S.WolfSurf(P).signed(pts).min())
    rows.append({'f': f, 't': round(f / fps, 3), 'blade_forearm': round(ang, 1), 'wrist_swing': round(wa, 1),
                 'wrist_twist': round(wt, 1), 'ua_roll': round(ur, 1), 'fa_roll': round(fr, 1),
                 'blade_rider_cm': round(d_rider * 100, 1), 'near': near, 'blade_wolf_cm': round(d_wolf * 100, 1),
                 'tip': np.round(tips[-1], 2).tolist(), 'hand': np.round(hands[-1], 2).tolist()})
tips, hands = np.array(tips), np.array(hands)
sp = np.linalg.norm(np.diff(tips, axis=0), axis=1) * fps
# blow: the frame-interval with the fastest tip, mid-interval time
k = int(sp.argmax())
out = {'blow_t': round((k + 0.5) / fps, 3), 'tip_speed_max': round(float(sp.max()), 2),
       'hand_path': round(float(np.linalg.norm(np.diff(hands, axis=0), axis=1).sum()), 2),
       'tip_path': round(float(np.linalg.norm(np.diff(tips, axis=0), axis=1).sum()), 2),
       'hand_u_range': [round(float(hands[:, 2].min()), 2), round(float(hands[:, 2].max()), 2)],
       'tip_speed': np.round(sp, 1).tolist()}
for b in ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand'):
    Rs = [P[I(b)][:3, :3] for _, P in Ps]
    w = np.array([np.degrees(np.arccos(np.clip((np.trace(Rs[i].T @ Rs[i + 1]) - 1) / 2, -1, 1)))
                  for i in range(nf - 1)]) * fps            # deg/s
    out[b] = {'step48_max': round(float(w.max() / 48), 1), 'acc_max': round(float(np.abs(np.diff(w)).max() * fps)),
              'step48_at': round((int(w.argmax()) + 0.5) / fps, 3)}
for key in ('blade_forearm', 'wrist_swing', 'wrist_twist', 'ua_roll', 'fa_roll', 'blade_rider_cm', 'blade_wolf_cm'):
    v = [r[key] for r in rows]
    out[key] = [min(v), max(v)]
bf = int(round(S.BITE * fps))
out['at_bite'] = rows[bf]


# 48 Hz as run_gates samples the runtime clip: rider bone bases slerped between the 30 fps keys, the wolf's pose
# matrices likewise (rotation slerp, translation lerp)
def lerp_pose(A_, B_, u):
    O = A_.copy()
    for i in range(len(A_)):
        O[i][:3, :3] = F.slerp_R(A_[i][:3, :3], B_[i][:3, :3], u)
        O[i][:3, 3] = (1 - u) * A_[i][:3, 3] + u * B_[i][:3, 3]
    return O


T48 = np.arange(0, (nf - 1) / fps + 1e-9, 1 / 48)
P48 = []
for t in T48:
    x = t * fps
    i = min(int(np.floor(x)), nf - 2)
    u = x - i
    b0, b1 = R.carry.copy(), R.carry.copy()
    b0[R.rider] = C['basis_' + clip][i]
    b1[R.rider] = C['basis_' + clip][i + 1]
    wolf = lerp_pose(R.wolf_pose(clip, i), R.wolf_pose(clip, i + 1), u)
    P48.append(R.fk(wolf, lerp_pose(b0, b1, u)))
Msw = np.array([P[I('Sword')] for P in P48])
# gates.json grip_point / tip are in the Sword node frame of the runtime glTF; GATE_PERM maps them to the dump bone frame
GATE_PERM = os.environ.get("GATE_PERM", "x,z,y")  # x,z,y = the node frame (gates.json tip was given Z-up)


def _perm(v):
    m = {"x": v[0], "y": v[1], "z": v[2], "-x": -v[0], "-y": -v[1], "-z": -v[2]}
    return np.array([m[k] for k in GATE_PERM.split(",")])


GRIP = _perm(np.array([0, 0, -0.05]))
TIP = _perm(np.array([-0.4032, 0, 2.48]))
pos = np.einsum('tij,j->ti', Msw[:, :3, :3], TIP) + Msw[:, :3, 3]
dirn = np.einsum('tij,j->ti', Msw[:, :3, :3], TIP - GRIP)
dirn /= np.linalg.norm(dirn, axis=1, keepdims=True)
vel = np.diff(pos, axis=0) * 48
spd = np.linalg.norm(vel, axis=1)
mid = (T48[:-1] + T48[1:]) / 2
dm = dirn[:-1] + dirn[1:]
dm /= np.linalg.norm(dm, axis=1, keepdims=True)
fwd = np.array([0, -1.0, 0])
point = np.degrees(np.arccos(np.clip(dm @ fwd, -1, 1)))
good = point <= 70
i = int(np.argmax(np.where(good, spd, -1)))
e = np.einsum('tij,j->ti', Msw[:, :3, :3], _perm(np.array([1.0, 0, 0])))
em = (e[i] + e[i + 1])
em /= np.linalg.norm(em)
flat = np.cross(dirn[i], e[i])
flat /= np.linalg.norm(flat)
es, fs = vel[i] @ em, vel[i] @ flat
out['gate_blow'] = {'t': round(float(mid[i]), 4), 'err_s': round(abs(float(mid[i]) - S.BITE), 4),
                    'speed_frac': round(float(spd[i] / spd.max()), 3), 'pointing': round(float(point[i]), 1),
                    'edge_share': round(abs(es) / max(np.hypot(es, fs), 1e-9), 3),
                    'edge_lead': round(float(es / max(spd[i], 1e-9)), 3),
                    'fastest_t': round(float(mid[int(spd.argmax())]), 4)}
for b in ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand', 'B_R_Clavicle', 'B_Spine2'):
    Rs = [P[I(b)][:3, :3] for P in P48]
    st = np.array([np.degrees(np.arccos(np.clip((np.trace(Rs[k].T @ Rs[k + 1]) - 1) / 2, -1, 1)))
                   for k in range(len(Rs) - 1)])
    w = st * 48
    out['g48_' + b] = {'step': round(float(st.max()), 1), 'step_t': round(float(mid[int(st.argmax())]), 3),
                       'acc': round(float(np.abs(np.diff(w)).max() * 48)),
                       'acc_t': round(float(T48[1 + int(np.abs(np.diff(w)).argmax())]), 3)}
out['tip_speed48'] = np.round(spd, 1).tolist()
print(json.dumps({k: v for k, v in out.items() if k not in ('tip_speed', 'tip_speed48', 'at_bite')}, indent=None))
print('tip speed', out['tip_speed'])
for r in rows:
    print(r)
if '--json' in A:
    Path(A[A.index('--json') + 1]).write_text(json.dumps({'summary': out, 'frames': rows}, indent=1))

if '--trace' in A:
    png, fr = A[A.index('--trace') + 1], int(A[A.index('--trace') + 2])
    wolf, P = Ps[fr]
    V = R.skin(P)
    T = R.tris
    rider_t = (R.group[T] == 3).all(1)
    cols = np.where(rider_t[:, None], np.array([0.55, 0.68, 0.85]), np.array([0.75, 0.73, 0.70]))
    M = P[I('Sword')]
    VV = np.vstack([V, (M[:3, :3] @ PV.T).T + M[:3, 3]])
    n0 = len(V)
    fc = np.asarray(_pm.faces).reshape(-1, 3)
    st = np.vstack([fc + n0, fc[:, ::-1] + n0])
    TT = np.vstack([T, st])
    cc = np.vstack([cols, np.tile([0.9, 0.15, 0.15], (len(st), 1))])
    # world tip path, one point per 30 fps frame
    wt = []
    for f in range(nf):
        Mf = Ps[f][1][I('Sword')]
        wt.append(Mf[:3, :3] @ TIP_NODE + Mf[:3, 3])
    wt = np.array(wt)
    rid = np.nonzero(R.group == 3)[0]
    fpts = np.vstack([V[rid], wt, VV[n0:]])
    SIZE = 520
    tiles = []
    for vn, d in (('front', (0, -1, 0.15)), ('right', (-1, 0, 0.1)), ('quarter', (-0.7, -0.7, 0.25))):
        tmp = str(HERE.parent / 'work' / f'_trace_{vn}.png')
        SR.render(VV, TT, np.array(d, float), (0, 0, 1), tmp, colours=cc, size=SIZE, frame_pts=fpts, margin=1.08,
                  smooth=True)
        im = Image.open(tmp).convert('RGB')
        dd, right, cu = SR._frame(np.array(d, float), (0, 0, 1))
        x, y = fpts @ right, fpts @ cu
        cx, cy = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2
        sc = SIZE / (max(x.max() - x.min(), y.max() - y.min()) * 1.08)
        pp = [((p @ right - cx) * sc + SIZE / 2, SIZE / 2 - (p @ cu - cy) * sc) for p in wt]
        dr = ImageDraw.Draw(im)
        for i in range(nf - 1):
            u = i / (nf - 2)
            dr.line([pp[i], pp[i + 1]], fill=(int(255 * u), int(220 * (1 - u)) + 30, 40), width=3)
        for i, q in enumerate(pp):
            r_ = 5 if i == bf else 2
            dr.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=(255, 255, 255) if i == bf else (255, 255, 0))
        dr.text((4, 3), f'{Path(A[0]).stem} tip path 0-0.8 s (green->red; white = bite {S.BITE}s), shown f{fr} '
                f'{fr / fps:.2f}s {vn}', fill=(255, 255, 0))
        tiles.append(im)
    sheet = Image.new('RGB', (SIZE * len(tiles), SIZE))
    for i, im in enumerate(tiles):
        sheet.paste(im, (i * SIZE, 0))
    sheet.save(png)
    print(png)
