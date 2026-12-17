"""Rider gates v2 (the solved rider clips: the rider moves, so the contacts and the arm gate run through every
clip at 5 fps; built from rider_gates.py) on the exported check GLB and the scimitar prop GLB (no Blender).
  grip      rise_of_baa/scripts/grip_audit_gate.py --side R --prop <prop> --node Sword on every clip (its own frames)
  static    g6-style contacts in the carry pose (the rider is rigid on Bone35, so its own contacts are the same in every
            clip; Standing 0 s): generalised winding numbers of the blade, hilt, forearms, hands and fingers against
            the rider's trunk (arm triangles left out), trousers, helmet and the other arm; count inside and deepest
            point (cm). The saddle horn is an open shell, so the left hand against it is signed by the horn's local
            cylinder (inside when nearer its centreline than the 75th percentile of the local radii) and sized by
            the distance to its mesh.
  wolf      every clip at 10 fps: blade, forearms, hands and fingers against the wolf and its small parts, by the
            nearest wolf vertex's normal (inside when behind it, within 6 cm), deepest per clip
  arm/hand  candy-wrap: skin ring radius round the elbow and the wrist, posed against bind (median and 10th
            percentile ratio), and edge stretch of the arm skin; finger through finger: phalanx capsules (bind skin
            radius) of neighbouring fingers and of the thumb against index and middle, posed overlap
Usage: python3 rider_gates_v2.py <body glb> <prop glb> <dump npz (labels)> <out json> [--skip-grip]"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parents[1]
REPO = N.parents[2]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402

ARGV = [a for a in sys.argv[1:] if not a.startswith('--')]
BODY, PROP, DUMP, OUTJ = (Path(a) for a in ARGV[:4])
OUT = {}
if '--skip-grip' not in sys.argv:
    gj = OUTJ.with_name(OUTJ.stem + '_grip.json')
    r = subprocess.run([sys.executable, str(REPO / 'level_generation' / 'creatures' / 'rise_of_baa' / 'scripts' /
                                            'grip_audit_gate.py'), str(BODY), '--side', 'R', '--prop', str(PROP),
                        '--node', 'Sword', '--json', str(gj)], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode not in (0, 1):
        print(r.stderr[-3000:])
    OUT['grip'] = {'exit': r.returncode, 'report': json.loads(gj.read_text()) if gj.exists() else None}

g = Glb(str(BODY))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
JN = [names[j] for j in m.joints]
SK = [p for p in m.primitives if p['skinned']]
X0 = np.vstack([p['positions'] for p in SK])
JI = np.vstack([p['joints'] for p in SK])
WT = np.vstack([p['weights'] for p in SK])
TT = np.vstack([p['triangles'] + o for p, o in zip(SK, np.cumsum([0] + [len(p['positions']) for p in SK])[:-1])])
D = np.load(DUMP, allow_pickle=True)
co = D['co']
dist, idx = cKDTree(np.c_[co[:, 0], co[:, 2], -co[:, 1]]).query(X0)
OUT['label_match_max'] = float(dist.max())
piece, group = D['piece'][idx], D['group'][idx]
DOM = np.array(JN)[JI[np.arange(len(JI)), WT.argmax(1)]].astype(str)
RIDER = group == 3
sock = ni['Sword']
pm = Model(Glb(str(PROP)))
PJ = pm.primitives[0]['positions']
PT = pm.primitives[0]['triangles']
blade = PJ[:, 1] > 0.33
inv = np.linalg.inv(m.inverse_binds)


def posed(clip, t):
    W = m.world(m.sample(clip, t))
    pal = W[m.joints] @ m.inverse_binds
    X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', WT, pal[JI]), np.c_[X0, np.ones(len(X0))])[:, :3]
    S = (np.c_[PJ, np.ones(len(PJ))] @ W[sock].T)[:, :3]
    return W, X, S


def tris(mask):
    return TT[mask[TT].all(1)]


ARMISH = np.isin(DOM, [f'B_{s}_{b}' for s in 'LR' for b in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]) | \
    np.char.startswith(DOM, 'B_L_Finger') | np.char.startswith(DOM, 'B_R_Finger')
LOW = {s: RIDER & (np.isin(DOM, [f'B_{s}_Forearm', f'B_{s}_Hand']) | np.char.startswith(DOM, f'B_{s}_Finger'))
       for s in 'LR'}
FING = {s: RIDER & np.char.startswith(DOM, f'B_{s}_Finger') for s in 'LR'}
T_TRUNK = tris(RIDER & (piece == 4) & ~ARMISH)
T_LEGS = tris(RIDER & (piece == 0))
T_HELMET = tris(RIDER & np.isin(piece, [15, 33]))
BARM = (group == 2) & (piece == 2)
T_BAR = tris(BARM)
T_ARM = {s: tris(RIDER & (piece == 4) & (np.isin(DOM, [f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand'])
                                         | np.char.startswith(DOM, f'B_{s}_Finger'))) for s in 'LR'}


def inside(P, V, T, thr=0.5):
    if len(P) == 0 or len(T) == 0:
        return {'inside': 0, 'depth_cm': 0.0}
    w = np.abs(G.winding(P, V, T))
    k = w > thr
    dep = float(G.point_tri_distance(P[k], V, T).max()) if k.any() else 0.0
    out = {'inside': int(k.sum()), 'depth_cm': round(dep * 100, 2)}
    if k.any():
        out['where'] = np.round(P[k].mean(0), 3).tolist()
    return out


def horn_sd(P, V):
    """Signed distance to the open horn shell, by the nearest triangle's face (point_tri_signed); the face sign is
    checked on a point 30 cm above the horn (glTF Y up)."""
    top = V[BARM].mean(0) + np.array([0, 0.3, 0])
    sign = 1.0 if G.point_tri_signed(top[None], V, T_BAR)[0] > 0 else -1.0
    return sign * G.point_tri_signed(P, V, T_BAR)


# ------------------------------------------------------------------ self contacts, every clip at 5 fps


def worse(acc, key, val, clip, t):
    if key not in acc or val['depth_cm'] > acc[key]['depth_cm'] or (
            val['depth_cm'] == acc[key]['depth_cm'] and val['inside'] > acc[key]['inside']):
        acc[key] = dict(val, clip=clip, t=round(float(t), 2))


st = {}
HORN_CLIPS = {'Standing', 'Walking', 'Running', 'Fidget', 'Hit', 'AttackMelee'}
for clip in m.clips:
    dur = m.clip_times(clip)[-1]
    for t in np.arange(0, dur + 1e-6, 0.2):
        W, X, S = posed(clip, float(t))
        for nm, T in (('trunk', T_TRUNK), ('legs', T_LEGS), ('helmet', T_HELMET)):
            worse(st, f'blade_in_{nm}', inside(S[blade], X, T), clip, t)
            worse(st, f'hilt_in_{nm}', inside(S[~blade], X, T), clip, t)
            for s_ in 'LR':
                worse(st, f'{s_}_forearm_hand_in_{nm}', inside(X[LOW[s_]], X, T), clip, t)
        worse(st, 'R_low_arm_in_L_arm', inside(X[LOW['R']], X, T_ARM['L']), clip, t)
        worse(st, 'L_low_arm_in_R_arm', inside(X[LOW['L']], X, T_ARM['R']), clip, t)
        worse(st, 'blade_in_L_arm', inside(S[blade], X, T_ARM['L']), clip, t)
        if clip in HORN_CLIPS:
            for nm, sel in (('L_fingers', FING['L']), ('L_palm', RIDER & (DOM == 'B_L_Hand'))):
                sd = horn_sd(X[sel], X)
                v = {'inside': int((sd < 0).sum()), 'depth_cm': round(float(max(0, -sd.min())) * 100, 2),
                     'within_1cm': int((sd < 0.01).sum()), 'nearest_cm': round(float(np.abs(sd).min()) * 100, 2)}
                worse(st, f'{nm}_in_horn', v, clip, t)
                k = f'{nm}_horn_nearest_worst'
                if k not in st or v['nearest_cm'] > st[k]['nearest_cm']:
                    st[k] = {'nearest_cm': v['nearest_cm'], 'clip': clip, 't': round(float(t), 2)}
OUT['contacts_self'] = st
for k, v in st.items():
    print('SELF', k, json.dumps(v))

# ------------------------------------------------------------------ against the wolf, every clip at 10 fps
WOLF = np.where(np.isin(group, [0, 1]))[0]
T_W = tris(np.isin(group, [0, 1]))
rid = {'blade': None, 'arms_hands': np.where(LOW['L'] | LOW['R'])[0]}
dyn = {}
for clip in m.clips:
    dur = m.clip_times(clip)[-1]
    worst = {k: {'inside': 0, 'depth_cm': 0.0, 't': None} for k in rid}
    for t in np.arange(0, dur + 1e-6, 0.1):
        W, X, S = posed(clip, float(t))
        V = X[WOLF]
        vn = np.zeros_like(X)
        fn = np.cross(X[T_W[:, 1]] - X[T_W[:, 0]], X[T_W[:, 2]] - X[T_W[:, 0]])
        for c in range(3):
            np.add.at(vn, T_W[:, c], fn)
        vn = vn[WOLF] / np.maximum(np.linalg.norm(vn[WOLF], axis=1, keepdims=True), 1e-12)
        tree = cKDTree(V)
        for k, sel in rid.items():
            P = S[blade] if k == 'blade' else X[sel]
            d, j = tree.query(P)
            sd = np.einsum('ij,ij->i', P - V[j], vn[j])
            bad = (d < 0.06) & (sd < 0)
            dep = float(-sd[bad].min()) if bad.any() else 0.0
            if dep * 100 > worst[k]['depth_cm']:
                worst[k] = {'inside': int(bad.sum()), 'depth_cm': round(dep * 100, 2), 't': round(float(t), 2)}
    dyn[clip] = worst
    print('WOLF', clip, json.dumps(worst))
OUT['contacts_wolf'] = dyn

# ------------------------------------------------------------------ arm and hand gate, every clip at 5 fps
jpos = {JN[k]: inv[k][:3, 3] for k in range(len(JN))}


def ring(Xs, A, B, C):
    """Distances to the limb axis of the skin within 4 cm of joint B along the limb (A-B-C)."""
    u = (B - A) / np.linalg.norm(B - A) + (C - B) / np.linalg.norm(C - B)
    u /= np.linalg.norm(u)
    v = Xs - B
    s = v @ u
    k = np.abs(s) < 0.04
    return np.linalg.norm(v[k] - np.outer(s[k], u), axis=1)


arm = {}
E = np.unique(np.sort(np.vstack([TT[:, [0, 1]], TT[:, [1, 2]], TT[:, [2, 0]]]), axis=1), axis=0)
for s in 'LR':
    sel = RIDER & np.isin(DOM, [f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand'])
    e = E[sel[E].all(1)]
    l0 = np.maximum(np.linalg.norm(X0[e[:, 0]] - X0[e[:, 1]], axis=1), 1e-9)
    rec = {'elbow': {'ring_median_ratio_min': 9.0}, 'wrist': {'ring_median_ratio_min': 9.0},
           'edge_stretch': {'min': 9.0, 'max': 0.0}}
    for clip in m.clips:
        dur = m.clip_times(clip)[-1]
        for t in np.arange(0, dur + 1e-6, 0.2):
            W, X, S = posed(clip, float(t))
            Wj = {names[j]: W[j][:3, 3] for j in range(len(names))}
            for jn, (a_, b_, c_) in (('elbow', (f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand')),
                                     ('wrist', (f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger2'))):
                rb = ring(X0[sel], jpos[a_], jpos[b_], jpos[c_])
                rp = ring(X[sel], Wj[a_], Wj[b_], Wj[c_])
                med = float(np.median(rp) / np.median(rb))
                p10 = float(np.percentile(rp, 10) / np.percentile(rb, 10))
                if med < rec[jn]['ring_median_ratio_min']:
                    rec[jn] = {'ring_median_ratio_min': round(med, 3), 'ring_p10_ratio': round(p10, 3),
                               'clip': clip, 't': round(float(t), 2)}
            ratio = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / l0
            es = rec['edge_stretch']
            if ratio.min() < es['min']:
                es.update({'min': round(float(ratio.min()), 3), 'min_at': [clip, round(float(t), 2)]})
            if ratio.max() > es['max']:
                es.update({'max': round(float(ratio.max()), 3), 'max_at': [clip, round(float(t), 2)]})
    arm[s] = rec
W, X, S = posed('Standing', 0.0)
Wj = {names[j]: W[j][:3, 3] for j in range(len(names))}


def chain(s, f):
    if f == 0:
        ch = [f'B_{s}_Finger0']
        while True:
            kids = [names[c] for c in g.json['nodes'][ni[ch[-1]]].get('children', [])
                    if names[c].startswith(f'B_{s}_Finger0')]
            if not kids:
                return ch
            ch.append(kids[0])
    return [f'B_{s}_Finger{f}', f'B_{s}_Finger{f}1', f'B_{s}_Finger{f}2']


def polyline(ch, P):
    pts = np.array([P[c] for c in ch])
    return np.vstack([pts, pts[-1] + 0.8 * (pts[-1] - pts[-2])])


def segd(Xs, A, B):
    t = np.clip((Xs - A) @ (B - A) / max((B - A) @ (B - A), 1e-12), 0, 1)
    return np.linalg.norm(Xs - (A + np.outer(t, B - A)), axis=1)


def pl_gap(P1, P2):
    t = np.linspace(0, 1, 10)
    A = np.vstack([P1[i] + np.outer(t, P1[i + 1] - P1[i]) for i in range(len(P1) - 1)])
    B = np.vstack([P2[i] + np.outer(t, P2[i + 1] - P2[i]) for i in range(len(P2) - 1)])
    return float(np.linalg.norm(A[:, None] - B[None], axis=-1).min())


fing = {}
for s in 'LR':
    caps = {}
    for f in range(5):
        ch = chain(s, f)
        Pb = polyline(ch, jpos)
        sel = RIDER & np.isin(DOM, ch)
        r = float(np.median(np.min([segd(X0[sel], Pb[i], Pb[i + 1]) for i in range(len(Pb) - 1)], axis=0)))
        caps[f] = (polyline(ch, Wj)[1:], r)            # from the first knuckle on (the roots sit side by side)
    for f1, f2 in ((1, 2), (2, 3), (3, 4), (0, 1), (0, 2)):
        gap = pl_gap(caps[f1][0], caps[f2][0])
        rr = caps[f1][1] + caps[f2][1]
        fing[f'{s}_{f1}{f2}'] = {'axis_gap_cm': round(gap * 100, 2), 'radii_cm': round(rr * 100, 2),
                                 'overlap_cm': round(max(0.0, rr - gap) * 100, 2)}
OUT['arm_hand'] = {'arms': arm, 'fingers': fing}
print('ARMHAND arms', json.dumps(arm))
print('ARMHAND fingers', json.dumps(fing))
OUTJ.write_text(json.dumps(OUT, indent=1))
print('GATES written', OUTJ)
