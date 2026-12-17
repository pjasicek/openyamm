"""Imp step 2: fit the LoMM GARGOYLE skeleton to the cleaned body as a new bind pose P (pure Python).

The glTF clips set every joint's local rotation and translation absolutely, so the bind pose may be any pose: the
mesh is bound where it stands (no transient skin) and the donor clips still give the donor's poses, as long as each
bone keeps the donor's local direction to its main child (the axis the clips rotate). P starts from the donor's Stand
clip at time 0; per joint in hierarchy order:
- translation: the donor's, with its length set by the parent's aim (main child), or moved freely onto a target
  (`free`: branch joints such as thighs, clavicles, wing roots), else scaled by `scale`;
- rotation: the donor's local rotation, then the least world rotation that points the bone's axis at its target
  (`aim`: a child joint's target, or a point for a leaf bone whose axis is the joint -> centroid of the vertices it
  carries in the donor's own mesh).
Targets are Blender coordinates (z up, front -y); the json holds glTF ones too. Writes the per-joint local TRS of P,
world positions and the bone tails used for the heat armature.
Args: <donor glb> <config json> <out json>"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion, trs_matrix
SRC, CFG, OUT = sys.argv[1:4]
cfg = json.load(open(CFG))
m = Model(Glb(SRC))
nodes = m.glb.json['nodes']
name = {i: n.get('name', str(i)) for i, n in enumerate(nodes)}
idx = {v: k for k, v in name.items()}


def b2g(p):
    return np.array([p[0], p[2], -p[1]], float)


def g2b(p):
    return [float(p[0]), float(-p[2]), float(p[1])]


def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -0.999999:
        axis = np.cross(a, [1, 0, 0])
        if np.linalg.norm(axis) < 1e-6: axis = np.cross(a, [0, 1, 0])
        axis /= np.linalg.norm(axis)
        return 2 * np.outer(axis, axis) - np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)


pose = m.sample(cfg.get('clip', 'Stand'), float(cfg.get('time', 0.0)))
# wing bones may start from another clip time (a hover frame whose wings are spread up like our bind):
# config wing_clip / wing_time / wing_prefix
if 'wing_clip' in cfg:
    wpose = m.sample(cfg['wing_clip'], float(cfg['wing_time']))
    for i in list(pose) + list(wpose):
        if name[i].startswith(cfg.get('wing_prefix', 'X')):
            pose[i] = wpose.get(i, m.rest[i])
# leaf axes: joint-local centroid of the donor vertices each joint dominates (bind space -> joint space via IBM)
leaf_axis = {}
for prim in m.primitives:
    if not prim['skinned']: continue
    dom = prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]
    hom = np.concatenate([prim['positions'], np.ones((len(prim['positions']), 1))], 1)
    for jn in np.unique(dom):
        local = (m.inverse_binds[jn] @ hom[dom == jn].T).T[:, :3]
        leaf_axis.setdefault(m.joints[jn], []).append(local)
leaf_axis = {k: np.concatenate(v).mean(0) for k, v in leaf_axis.items()}
SC = float(cfg.get('scale', 1.0))
free = {k: b2g(v) for k, v in cfg.get('free', {}).items()}
aim = cfg.get('aim', {})            # bone -> child name or [x,y,z] (leaf target)
targets = {k: b2g(v) for k, v in cfg.get('targets', {}).items()}   # child joint targets for aims by name
W = {}; out = {}; lenset = {}
JOINTS = set(m.joints)
for i in [k for k in m.order if k in JOINTS]:
    t0, r0, s0 = (np.array(x, float) for x in pose.get(i, m.rest[i]))
    p = m.parent[i]
    Wp = W[p] if p >= 0 else np.eye(4)
    n = name[i]
    if n in free:
        t = np.linalg.inv(Wp) @ np.append(free[n], 1.0); t = t[:3]
        # parent scale is 1 everywhere in the donor
    elif n in lenset:
        t = lenset[n]
    else:
        t = t0 * SC
    pos = (Wp @ np.append(t, 1.0))[:3]
    R = Wp[:3, :3] @ quaternion_matrix(r0)[:3, :3]
    a = aim.get(n)
    rep = {}
    if a is not None:
        if isinstance(a, str):
            c = idx[a]
            tc0 = np.array(pose.get(c, m.rest[c])[0], float)
            axis = tc0
            T = targets[a] if a in targets else free.get(a)
        else:
            axis = leaf_axis.get(i)
            T = b2g(a)
        if axis is not None and T is not None and np.linalg.norm(axis) > 1e-6:
            d = T - pos
            cur = R @ axis
            Rm = rot_between(cur, d)
            R = Rm @ R
            ang = float(np.degrees(np.arccos(np.clip(np.dot(cur, d) / np.linalg.norm(cur) / np.linalg.norm(d), -1, 1))))
            rep = {'aim_deg': round(ang, 1), 'len_donor': round(float(np.linalg.norm(axis)), 4),
                   'len_ours': round(float(np.linalg.norm(d)), 4)}
            if isinstance(a, str):
                lenset[a] = tc0 / np.linalg.norm(tc0) * float(np.linalg.norm(d))
    Wi = np.eye(4); Wi[:3, :3] = R; Wi[:3, 3] = pos
    W[i] = Wi
    Rl = Wp[:3, :3].T @ R
    q = matrix_quaternion(np.vstack([np.hstack([Rl, np.zeros((3, 1))]), [0, 0, 0, 1]]))
    out[n] = {'parent': name[p] if p >= 0 else None, 't': [float(x) for x in t], 'r': [float(x) for x in q],
              's': [float(x) for x in s0], 'world_gltf': [float(x) for x in pos], 'world_blender': g2b(pos), **rep}
# tails for the heat armature: aimed child / leaf target / the joint's leaf axis in P / a short stub
for i in [k for k in m.order if k in JOINTS]:
    n = name[i]; a = aim.get(n)
    if isinstance(a, str):
        tail = out[a]['world_gltf']
    elif a is not None:
        tail = list(b2g(a))
    elif i in leaf_axis and np.linalg.norm(leaf_axis[i]) > 1e-4:
        tail = list((W[i] @ np.append(leaf_axis[i], 1.0))[:3])
    else:
        kids = [c for c in nodes[i].get('children', []) if c in JOINTS]
        tail = out[name[kids[0]]]['world_gltf'] if kids else list(W[i][:3, 3] + W[i][:3, 1] * 0.03)
    if np.linalg.norm(np.array(tail) - W[i][:3, 3]) < 0.005:
        tail = list(W[i][:3, 3] + W[i][:3, 1] * 0.03)
    out[n]['tail_blender'] = g2b(tail)
json.dump({'donor': SRC, 'config': CFG, 'wing_aim_sum': round(sum(v.get('aim_deg', 0) for k, v in out.items() if k.startswith(cfg.get('wing_prefix', 'X'))), 1), 'joints': out, 'order': [name[i] for i in m.order if i in JOINTS]}, open(OUT, 'w'), indent=1)
for n, v in out.items():
    if 'aim_deg' in v:
        print('AIM %-18s %6.1f deg  donor %.3f ours %.3f' % (n, v['aim_deg'], v['len_donor'], v['len_ours']))
print('FIT', OUT, len(out))
