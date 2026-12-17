"""Puts the new figure into a copy of the base fire elemental GLB. Rotation keys, the flame cage, fringe, fx, their
bones and every clip stay; what changes:
- the figure bones' rest translations take the new body's proportions. Each bone keeps the base's rest rotation;
  its rest position is its parent's plus the mesh's own parent-to-child offset turned by the parent's swing (the
  rotation taking the base's bone direction onto the mesh's), so the new rest skeleton is the base's pose with the
  mesh's lengths. Clip translation keys of those bones move by the same rest change (only Root and Hips move in the
  clips); inverse bind matrices are recomputed; the fx quads on BurstL/R follow their hands;
- the body primitive of each LOD mesh: the mesh (Meshy's A-pose, mesh frame) scaled into the base's frame (Hips on
  the base's Hips, height Head-to-ankle the base's) and posed into the new rest by linear blend skinning with its own
  weights (v = sum w_k (Rs_k^T (v - M_k) + N_k));
- one material per tier (KHR_materials_variants rob_a, rob_b, ...), lit, with an emissive map per tier when
  <prefix>_emissive.png exists; the base's unlit Body_A/B/C materials, region mask and ramps go;
- with cage=<dir>: the flame cage, fringe and fx primitives get a copy of their material per tier whose
  <dir>/cage_<tier>_<flame|fringe|fx>.png exists (cage_tiers.py; same sampler, extras and uv scroll), mapped by
  KHR_materials_variants; the first tier keeps the base's.
Usage: splice_fe.py <base glb> <rig_joints.json> <out glb> <lod0 npz> <lod1 npz> <lod2 npz> <tier>=<maps prefix> ...
       [cage=<dir>]
Writes <out glb> and <out glb>.splice.json (scale, offsets, per-bone swing angles and length ratios)."""
import json
import os
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb, png  # noqa: E402
from PIL import Image  # noqa: E402

base_path, joints_path, out_path = sys.argv[1:4]
lod_paths = sys.argv[4:7]
TWIST_SHARE = float(os.environ.get("TWIST_SHARE", "-1"))   # gates fe1: 0.5 doubled the wrist roll; -1 equals the base
tiers = [a.split('=', 1) for a in sys.argv[7:]]
cage_dir = next((p for t, p in tiers if t == 'cage'), None)
tiers = [(t, p) for t, p in tiers if t != 'cage']
G = Glb(base_path)
gd = G.doc
nodes = gd['nodes']
names = [n.get('name') for n in nodes]
parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i


def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def local(i, trans=None):
    n = nodes[i]
    assert 'matrix' not in n
    M = np.eye(4)
    M[:3, :3] = quat_mat(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1]))
    M[:3, 3] = n.get('translation', [0, 0, 0]) if trans is None else trans
    return M


def world_all(trans=None):
    out = {}

    def w(i):
        if i in out:
            return out[i]
        M = local(i, None if trans is None or i not in trans else trans[i])
        if i in parent:
            M = w(parent[i]) @ M
        out[i] = M
        return M
    for i in range(len(nodes)):
        w(i)
    return out


WB = world_all()
skin = gd['skins'][0]
sj = skin['joints']
jname = [names[i] for i in sj]
FX = {'Root', 'Cage1', 'Cage2', 'Cage3', 'Cage4', 'Cage5', 'Cage6', 'CageW1', 'CageW2', 'CageW3', 'CageW4',
      'CageW5', 'CageW6', 'FxEmbers', 'FxSparks', 'FxStar', 'BurstL', 'BurstR'}
figure = [n for n in jname if n not in FX]
idx = {n: names.index(n) for n in jname}
for n in figure:
    assert np.allclose(nodes[idx[n]].get('scale', [1, 1, 1]), 1, atol=1e-5), n
B = {n: WB[idx[n]][:3, 3] for n in jname}
RB = {n: WB[idx[n]][:3, :3] for n in jname}
pname = {n: names[parent[idx[n]]] for n in jname if idx[n] in parent}

# mesh joints into the glTF frame
JM = json.load(open(joints_path))['joints']
q = lambda p: np.array([p[0], p[2], -p[1]], float)
hb = B['Head'][1] - (B['LeftFoot'][1] + B['RightFoot'][1]) / 2
hm = JM['Head'][2] - (JM['LeftFoot'][2] + JM['RightFoot'][2]) / 2
S = hb / hm
T = B['Hips'] - S * q(JM['Hips'])
to_g = lambda p: S * q(p) + T
M = {n: to_g(JM[n]) for n in JM}

# swings
main_child = {'Hips': 'Spine', 'Spine2': 'Neck', 'LeftHand': 'LeftHandMiddle1', 'RightHand': 'RightHandMiddle1'}
kids = {n: [c for c in figure if pname.get(c) == n] for n in figure}
for n in figure:
    if n not in main_child and kids[n]:
        main_child[n] = kids[n][0]
second = {'Hips': ('LeftUpLeg', 'RightUpLeg'), 'Spine2': ('LeftArm', 'RightArm'),
          'LeftHand': ('LeftHandIndex1', 'LeftHandPinky1'), 'RightHand': ('RightHandIndex1', 'RightHandPinky1')}


def unit(v):
    return v / np.linalg.norm(v)


def swing(a, b):
    """Smallest rotation taking unit a onto unit b."""
    v = np.cross(a, b); c = float(np.dot(a, b))
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * (1 / (1 + c))


def kabsch(A, Bv, w):
    H = sum(wi * np.outer(a, b) for a, b, wi in zip(A, Bv, w))
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    return Vt.T @ np.diag([1, 1, d]) @ U.T


Rs = {}
angle = {}


def solve(n):
    if n in Rs:
        return Rs[n]
    if n in second:
        c = main_child[n]; l, r = second[n]
        A = [unit(B[c] - B[n]), unit(B[l] - B[r])]
        Bm = [unit(M[c] - M[n]), unit(M[l] - M[r])]
        # make the secondary orthogonal to the primary on both sides
        A[1] = unit(A[1] - A[0] * np.dot(A[1], A[0])); Bm[1] = unit(Bm[1] - Bm[0] * np.dot(Bm[1], Bm[0]))
        A.append(np.cross(A[0], A[1])); Bm.append(np.cross(Bm[0], Bm[1]))
        R = kabsch(A, Bm, [1, 1, 1])
    elif n in main_child:
        R = swing(unit(B[main_child[n]] - B[n]), unit(M[main_child[n]] - M[n]))
    else:
        R = solve(pname[n])
    Rs[n] = R
    return R


def axis_angle(a, t):
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def twist_about(R, a):
    """Twist angle of rotation R about unit axis a (swing-twist decomposition)."""
    w = np.sqrt(max(0.0, 1 + np.trace(R))) / 2
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (4 * max(w, 1e-9))
    return 2 * np.arctan2(float(v @ a), w)


# the feet keep the mesh's pointed toes (the clips' foot motion still applies relative to the shin); the hand's
# roll against the forearm (71 and 63 degrees) is dropped by default (TWIST_SHARE -1: no skin twist, wrist and forearm
# roll as the base's); TWIST_SHARE >= 0 puts that share on the forearm instead (the wrist keeps the rest)
for side in ('Left', 'Right'):
    for n in (f'{side}Foot', f'{side}ToeBase'):
        Rs[n] = solve(f'{side}Leg')
twist = {}
for side in ('Left', 'Right'):
    fa, h = f'{side}ForeArm', f'{side}Hand'
    a = unit(M[h] - M[fa])
    th = twist_about(solve(h) @ solve(fa).T, a)
    if TWIST_SHARE < 0:     # the hand drops the roll: no skin twist, the palm keeps the mesh's own roll
        Rs[h] = axis_angle(a, -th) @ Rs[h]
    else:
        Rs[fa] = axis_angle(a, TWIST_SHARE * th) @ Rs[fa]
    twist[side] = round(float(np.degrees(th)), 1)
for n in figure:
    solve(n)
    angle[n] = round(float(np.degrees(np.arccos(np.clip((np.trace(Rs[n]) - 1) / 2, -1, 1)))), 1)
print('HAND TWIST against the forearm (deg)', twist, 'forearm share', TWIST_SHARE)
# new rest positions
N = {}


def place(n):
    if n in N:
        return N[n]
    if n == 'Hips':
        N[n] = M['Hips'].copy()
    else:
        p = pname[n]
        N[n] = place(p) + Rs[p].T @ (M[n] - M[p])
    return N[n]


for n in figure:
    place(n)
for n in ('BurstL', 'BurstR'):
    N[n] = N[pname[n]] + (B[n] - B[pname[n]])
ratio = {n: round(float(np.linalg.norm(N[n] - N[pname[n]]) / max(np.linalg.norm(B[n] - B[pname[n]]), 1e-9)), 3)
         for n in figure if n != 'Hips'}
# new local translations
new_t = {}
for n in figure + ['BurstL', 'BurstR']:
    p = pname[n]
    Np = N[p] if p in N else B[p]
    new_t[idx[n]] = RB[p].T @ (N[n] - Np)
old_t = {i: np.array(nodes[i].get('translation', [0, 0, 0]), float) for i in new_t}
# check: with these translations and the base's rest rotations the skeleton stands at N (the base pose, new lengths)
check = world_all({i: t for i, t in new_t.items()})
for n in figure + ['BurstL', 'BurstR']:
    assert np.allclose(check[idx[n]][:3, 3], N[n], atol=1e-5), n
    assert np.allclose(check[idx[n]][:3, :3], RB[n], atol=1e-5), n


def mat_quat(R):
    """Rotation matrix -> glTF quaternion [x, y, z, w] (Shepperd: largest component first)."""
    t = np.trace(R)
    c = int(np.argmax([t, R[0, 0], R[1, 1], R[2, 2]]))
    if c == 0:
        s = np.sqrt(1 + t) * 2
        q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, s / 4]
    elif c == 1:
        s = np.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        q = [s / 4, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s]
    elif c == 2:
        s = np.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        q = [(R[0, 1] + R[1, 0]) / s, s / 4, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s]
    else:
        s = np.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        q = [(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, s / 4, (R[1, 0] - R[0, 1]) / s]
    q = np.array(q); return q / np.linalg.norm(q)


# node rest = the mesh's own pose (the bind pose): each figure joint at its mesh joint, its frame the base's turned
# by the swing. Clip keys (rotations as they were, translations moved above) give the same joint world transforms
# as the base's, so a clip pose skins the A-pose mesh in one blend; inverse binds are the plain inverse rest.
pose = {}
for n in figure:
    Pk = np.eye(4); Pk[:3, :3] = Rs[n] @ RB[n]; Pk[:3, 3] = M[n]; pose[n] = Pk
for n in figure:
    i = idx[n]; p = parent[i]
    Pp = pose[names[p]] if names[p] in pose else WB[p]
    L = np.linalg.inv(Pp) @ pose[n]
    nodes[i]['translation'] = [float(x) for x in L[:3, 3]]
    nodes[i]['rotation'] = [float(x) for x in mat_quat(L[:3, :3])]
    nodes[i].pop('scale', None)
WN = world_all()
for n in figure:
    assert np.allclose(WN[idx[n]], pose[n], atol=1e-5), n
ibm = np.stack([np.linalg.inv(WN[i]) for i in sj]).astype(np.float32)
G.set_accessor(skin['inverseBindMatrices'], ibm.transpose(0, 2, 1).reshape(-1, 16))
# clip translation keys
moved = 0
for anim in gd['animations']:
    for ch in anim['channels']:
        i = ch['target']['node']
        if ch['target']['path'] == 'translation' and i in new_t:
            s = anim['samplers'][ch['sampler']]
            out = G.accessor(s['output']) + (new_t[i] - old_t[i])
            acc = dict(gd['accessors'][s['output']]); acc.pop('sparse', None)
            gd['accessors'].append(acc); s['output'] = len(gd['accessors']) - 1
            G.set_accessor(s['output'], out.astype(np.float32)); moved += 1


# Attack correction: the new hands are larger than the base's and meet at the gather (gap 1 mm at 0.54 s against
# the base's 58 mm), so each upper arm turns outward about the body's vertical by SPREAD_DEG under a raised-cosine
# window (SPREAD_T0..SPREAD_T1 s): keys only, smooth in and out, nothing outside the window changes.
SPREAD_DEG = float(os.environ.get('SPREAD_DEG', '13'))    # 13: gap 50-60 mm, as the base's (try_spread.sh)
HAIR_LAG = float(os.environ.get('HAIR_LAG', '0.9'))     # try_hair.sh: Hit plume 480 mm out of the cage -> inside
HAIR_BONE = os.environ.get('HAIR_BONE', 'Cage5')        # Spine2 only reached 330 mm: Hit leans the torso back
HAIR_Y0 = float(os.environ.get('HAIR_Y0', '0.2'))     # metres above the Head joint (the skull top is about 0.17)
SPREAD_T0, SPREAD_T1 = 0.34, 0.76


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


spread_keys = 0
for anim in gd['animations']:
    if anim['name'] != 'Attack' or SPREAD_DEG == 0:
        continue
    for ch in anim['channels']:
        i = ch['target']['node']
        side = {'LeftArm': 1.0, 'RightArm': -1.0}.get(names[i])
        if side is None or ch['target']['path'] != 'rotation':
            continue
        s = anim['samplers'][ch['sampler']]
        tt = G.accessor(s['input']); out = G.accessor(s['output']).astype(float).copy()
        axis = WB[parent[i]][:3, :3].T @ np.array([0.0, 1.0, 0.0])      # world up in the parent's (base) frame
        axis /= np.linalg.norm(axis)
        for k, t in enumerate(tt):
            if SPREAD_T0 < t < SPREAD_T1:
                w = 0.5 - 0.5 * np.cos(2 * np.pi * (t - SPREAD_T0) / (SPREAD_T1 - SPREAD_T0))
                h = np.radians(side * SPREAD_DEG * w) / 2
                out[k] = qmul(np.r_[axis * np.sin(h), np.cos(h)], out[k]); spread_keys += 1
        acc = dict(gd['accessors'][s['output']]); acc.pop('sparse', None)
        gd['accessors'].append(acc); s['output'] = len(gd['accessors']) - 1
        G.set_accessor(s['output'], out.astype(np.float32))
print('ATTACK SPREAD', SPREAD_DEG, 'deg on', spread_keys, 'keys')
# non-body primitives (shells, fringe, fx) re-expressed in the new bind: v' = sum w_k WN_k WB_k^-1 v (identity for
# the cage bones; the fx quads on BurstL/R move with the hands' new bind)
rebind = np.stack([WN[i] @ np.linalg.inv(WB[i]) for i in sj])
body_mats = {i for i, m in enumerate(gd['materials']) if m['name'].startswith('FireElemental_Body')}
body_node = next(i for i, n in enumerate(nodes) if 'mesh' in n and 'skin' in n)
lod_meshes = [nodes[body_node]['mesh']] + list(gd['meshes'][nodes[body_node]['mesh']]['extras']['openyamm_lods'])
assert len(lod_meshes) == 3, lod_meshes
done_acc = set()
# materials per tier
old_mats = gd['materials']
new_mats = [m for i, m in enumerate(old_mats) if i not in body_mats]
mat_map = {i: new_mats.index(m) for i, m in enumerate(old_mats) if i not in body_mats}
gd['materials'] = new_mats
first_tier_mat = len(gd['materials'])
for tier, prefix in tiers:
    tex = {}
    for kind in ('basecolor', 'metal_rough', 'normal', 'emissive'):
        path = f'{prefix}_{kind}.png'
        if not os.path.exists(path):
            continue
        gd['images'].append({'name': f'rob_fe_{tier}_{kind}', 'mimeType': 'image/png'})
        G.set_image(len(gd['images']) - 1, png(Image.open(path).convert('RGB')))
        gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
        tex[kind] = len(gd['textures']) - 1
    mat = {'name': f'Rob_FE_{tier.upper()}', 'pbrMetallicRoughness': {
        'baseColorTexture': {'index': tex['basecolor']}, 'metallicRoughnessTexture': {'index': tex['metal_rough']},
        'metallicFactor': 0}, 'normalTexture': {'index': tex['normal']}, 'extras': {'openyamm_specular': 0}}
    if 'emissive' in tex:
        mat['emissiveTexture'] = {'index': tex['emissive']}
        mat['emissiveFactor'] = [1.0, 1.0, 1.0]
    gd['materials'].append(mat)
# per-tier cage materials: {material of the cage part: [material per tier]}
cage_var = {}
if cage_dir and len(tiers) > 1:
    for j in sorted(set(mat_map.values())):
        base_mat = gd['materials'][j]
        part = base_mat['name'].split('_')[-1].lower()
        if part not in ('flame', 'fringe', 'fx'):
            continue
        per = [j]
        for tier, _ in tiers[1:]:
            path = os.path.join(cage_dir, f'cage_{tier}_{part}.png')
            if not os.path.exists(path):
                per.append(j); continue
            src_tex = gd['textures'][base_mat['pbrMetallicRoughness']['baseColorTexture']['index']]
            gd['images'].append({'name': f'rob_fe_{tier}_cage_{part}', 'mimeType': 'image/png'})
            G.set_image(len(gd['images']) - 1, png(Image.open(path).convert('RGBA')))
            gd['textures'].append(dict(src_tex, source=len(gd['images']) - 1))
            m = json.loads(json.dumps(base_mat))
            m['name'] = f"{base_mat['name']}_{tier.upper()}"
            m['pbrMetallicRoughness']['baseColorTexture']['index'] = len(gd['textures']) - 1
            gd['materials'].append(m); per.append(len(gd['materials']) - 1)
        cage_var[j] = per
    print('CAGE VARIANTS', {gd['materials'][j]['name']: per for j, per in cage_var.items()})
report_lods = []
for lod, (mi, npz) in enumerate(zip(lod_meshes, lod_paths)):
    mesh = gd['meshes'][mi]
    D = np.load(npz)
    co = np.array([to_g(p) for p in D['co']])
    Wn = D['W'].astype(np.float64).copy(); bn = list(D['names'])
    # the flame hair's plume lags the head: above HAIR_Y0 over the Head joint, the rigid Head weight hands over to
    # HAIR_BONE (the cage bone at head height) linearly up to HAIR_LAG at the tip: the plume tip rides the flame cage,
    # so Hit's head snap no longer throws it out of the cage
    if HAIR_LAG > 0:
        if HAIR_BONE not in bn:
            bn.append(HAIR_BONE); Wn = np.c_[Wn, np.zeros(len(Wn))]
        hc, sc = bn.index('Head'), bn.index(HAIR_BONE)
        y0 = M['Head'][1] + HAIR_Y0
        hair = (Wn[:, hc] > 0.99) & (co[:, 1] > y0)
        if hair.any():
            lag = np.clip((co[:, 1] - y0) / (co[hair, 1].max() - y0), 0, 1) * HAIR_LAG * hair
            Wn[:, sc] += lag * Wn[:, hc]; Wn[:, hc] *= 1 - lag
        print('HAIR LAG', HAIR_LAG, 'to', HAIR_BONE, 'lod', lod, 'vertices', int(hair.sum()))
    cols = [jname.index(b) for b in bn]
    # vertices stay in the mesh's pose (the bind pose); the rest shape is only measured
    tot = Wn.sum(1)[:, None]
    assert (tot > 0.999).all(), float(tot.min())
    rest = np.zeros_like(co)
    for c, b in enumerate(bn):      # FX bones (the hair's cage bone) keep their rest: the vertex stays
        rest += Wn[:, c][:, None] * (((co - M[b]) @ Rs[b] + N[b]) if b in M else co)
    rest /= tot
    out = co
    tris = D['tris']; cuv = D['corner_uv'] if 'corner_uv' in D.files else np.zeros((len(D['tris']), 3, 2))
    # split vertices per (vertex, uv)
    key = np.concatenate([tris.reshape(-1, 1).astype(np.float64), np.round(cuv.reshape(-1, 2), 7)], 1)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    vid = uniq[:, 0].astype(np.int64)
    pos = out[vid]; uv = uniq[:, 1:].copy(); uv[:, 1] = 1 - uv[:, 1]
    # smooth normals on welded positions (area weighted)
    fn = np.cross(out[tris[:, 1]] - out[tris[:, 0]], out[tris[:, 2]] - out[tris[:, 0]])
    vn = np.zeros_like(out)
    for k in range(3):
        np.add.at(vn, tris[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    nrm = vn[vid]
    # top 4 influences
    WJ = np.zeros((len(out), len(sj)), np.float32)
    for c, b in enumerate(bn):
        WJ[:, jname.index(b)] += Wn[:, c]
    top = np.argsort(-WJ, 1)[:, :4]
    tw = np.take_along_axis(WJ, top, 1)
    tw /= tw.sum(1, keepdims=True)
    joints4 = top[vid].astype(np.uint16); weights4 = tw[vid].astype(np.float32)
    indices = inv.reshape(-1).astype(np.uint32)
    prims = []
    for p in mesh['primitives']:
        if p.get('material') in body_mats:
            continue
        p['material'] = mat_map[p['material']]
        if p['material'] in cage_var:
            p.setdefault('extensions', {})['KHR_materials_variants'] = {'mappings': [
                {'material': m, 'variants': [k]} for k, m in enumerate(cage_var[p['material']])]}
        # non-body primitives re-expressed in the new bind
        a = p['attributes']
        if a['POSITION'] not in done_acc:
            P0 = G.accessor(a['POSITION']).astype(np.float64); J0 = G.accessor(a['JOINTS_0']).astype(np.int64)
            W0 = G.accessor(a['WEIGHTS_0']).astype(np.float64)
            Mv = (W0[:, :, None, None] * rebind[J0]).sum(1)
            P1 = np.einsum('nij,nj->ni', Mv[:, :3, :3], P0) + Mv[:, :3, 3]
            if np.abs(P1 - P0).max() > 1e-6:
                acc = dict(gd['accessors'][a['POSITION']]); gd['accessors'].append(acc)
                a['POSITION'] = len(gd['accessors']) - 1
                G.set_accessor(a['POSITION'], P1.astype(np.float32))
                if 'NORMAL' in a:
                    N0 = G.accessor(a['NORMAL']).astype(np.float64)
                    N1 = np.einsum('nij,nj->ni', Mv[:, :3, :3], N0)
                    N1 /= np.maximum(np.linalg.norm(N1, axis=1, keepdims=True), 1e-12)
                    acc = dict(gd['accessors'][a['NORMAL']]); gd['accessors'].append(acc)
                    a['NORMAL'] = len(gd['accessors']) - 1
                    G.set_accessor(a['NORMAL'], N1.astype(np.float32))
            done_acc.add(a['POSITION'])
        prims.append(p)

    def add(arr, typ, ctype, minmax=False, target=34962):
        gd['bufferViews'].append({'buffer': 0, 'byteLength': 0, 'target': target})
        acc = {'bufferView': len(gd['bufferViews']) - 1, 'componentType': ctype, 'count': len(arr), 'type': typ}
        if minmax:
            acc['min'] = [0.0] * arr.shape[1]; acc['max'] = [0.0] * arr.shape[1]
        gd['accessors'].append(acc)
        G.set_accessor(len(gd['accessors']) - 1, arr)
        return len(gd['accessors']) - 1
    body = {'attributes': {'POSITION': add(pos.astype(np.float32), 'VEC3', 5126, True),
                           'NORMAL': add(nrm.astype(np.float32), 'VEC3', 5126),
                           'TEXCOORD_0': add(uv.astype(np.float32), 'VEC2', 5126),
                           'JOINTS_0': add(joints4, 'VEC4', 5123),
                           'WEIGHTS_0': add(weights4, 'VEC4', 5126)},
            'indices': add(indices if len(pos) > 65535 else indices.astype(np.uint16), 'SCALAR',
                           5125 if len(pos) > 65535 else 5123, target=34963),
            'material': first_tier_mat}
    if len(tiers) > 1:
        body['extensions'] = {'KHR_materials_variants': {'mappings': [
            {'material': first_tier_mat + k, 'variants': [k]} for k in range(len(tiers))]}}
    mesh['primitives'] = [body] + prims          # body first, as the base (opaque before the blended shells)
    report_lods.append({'mesh': mesh.get('name'), 'body_triangles': int(len(tris)), 'vertices': int(len(pos))})
if len(tiers) > 1:
    gd.setdefault('extensions', {})['KHR_materials_variants'] = {'variants': [{'name': f'rob_{t}'} for t, _ in tiers]}
    gd['extensionsUsed'] = sorted(set(gd.get('extensionsUsed', [])) | {'KHR_materials_variants'})
# drop textures/images nothing references any more
used_tex = set()


def scan(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k.endswith('Texture') and isinstance(v, dict) and 'index' in v:
                used_tex.add(v['index'])
            elif k == 'openyamm_region_mask' and isinstance(v, dict) and 'index' in v:
                used_tex.add(v['index'])
            scan(v)
    elif isinstance(o, list):
        for v in o:
            scan(v)


scan(gd['materials'])
tex_order = sorted(used_tex)
tmap = {o: n for n, o in enumerate(tex_order)}
img_order = sorted({gd['textures'][t]['source'] for t in tex_order})
imap = {o: n for n, o in enumerate(img_order)}
gd['textures'] = [dict(gd['textures'][t], source=imap[gd['textures'][t]['source']]) for t in tex_order]
gd['images'] = [gd['images'][i] for i in img_order]


def remap_tex(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if (k.endswith('Texture') or k == 'openyamm_region_mask') and isinstance(v, dict) and 'index' in v:
                v['index'] = tmap[v['index']]
            else:
                remap_tex(v)
    elif isinstance(o, list):
        for v in o:
            remap_tex(v)


remap_tex(gd['materials'])
# drop accessors nothing uses
used = set()
for m in gd['meshes']:
    for p in m['primitives']:
        used |= set(p['attributes'].values()) | {p['indices']}
        for t in p.get('targets', []):
            used |= set(t.values())
for s in gd['skins']:
    used.add(s['inverseBindMatrices'])
for a in gd.get('animations', []):
    for s in a['samplers']:
        used |= {s['input'], s['output']}
order = sorted(used)
amap = {old: new for new, old in enumerate(order)}
gd['accessors'] = [gd['accessors'][i] for i in order]
for m in gd['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
        p['indices'] = amap[p['indices']]
for s in gd['skins']:
    s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
for a in gd.get('animations', []):
    for s in a['samplers']:
        s['input'], s['output'] = amap[s['input']], amap[s['output']]
G.save(out_path)
rep = {'scale': float(S), 'offset': [float(x) for x in T], 'swing_deg': angle, 'length_ratio': ratio,
       'translation_channels_moved': moved, 'lods': report_lods, 'tiers': [t for t, _ in tiers],
       'rest_world': {n: [round(float(x), 4) for x in N[n]] for n in N}}
json.dump(rep, open(out_path + '.splice.json', 'w'), indent=1)
print('SPLICED', out_path, 'scale', round(float(S), 4), 'lods', report_lods, 'moved channels', moved)
print('SWING', {k: v for k, v in angle.items() if v > 5})
print('RATIO', ratio)
