"""Skirt settle for the corpse (Witch, 2026-12-11): the skirt panels and front flap are weighted mostly to the pelvis
(rig_wi.py), so lying on her back they keep their standing cone and stand up round the boots like a funnel. A leaf
joint `Skirt` is added under Bip01 Pelvis with the pelvis's bind (its local z turned to the body's forward axis), and
each panel vertex hands part of its pelvis weight to it. With no keys the joint follows the pelvis exactly, so every
other clip is unchanged. In Death (smoothstep over normalised time U0..U1) and Dead it scales its local z by S: the
panels flatten toward the plane through the pelvis across the body (the floor plane when she lies on her back).

Per panel vertex (pelvis weight >= 0.45 below the hips) the flattening it may take is limited by the legs: f, its
forward offset from the pelvis plane, may shrink to S x f but not past the leg surface under it (the front-most or
back-most leg vertex within 3.5 cm across and up, plus CLEAR), so no panel sinks into a thigh or a boot. That factor
e becomes the weight handed over, w = (1 - e) / (1 - S), at most the vertex's pelvis weight; w is smoothed over the
mesh (4 rounds of neighbour mean, never raised above its own limit).
Usage: skirt_settle.py <in glb> <out glb> [--s 0.2] [--u0 0.4] [--u1 0.7] [--clear 0.015]"""
import argparse, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--s', type=float, default=0.2); ap.add_argument('--u0', type=float, default=0.4)
ap.add_argument('--u1', type=float, default=0.7); ap.add_argument('--clear', type=float, default=0.015)
a = ap.parse_args()
g = Glb(Path(a.src)); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
assert 'Skirt' not in ni, 'already settled'
skin = doc['skins'][0]; joints = skin['joints']; jn = [names[j] for j in joints]
IBM = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
jp = jn.index('Bip01 Pelvis'); Bp = np.linalg.inv(IBM[jp])
sc = np.linalg.norm(Bp[:3, :3], axis=0); Rp = Bp[:3, :3] / sc
w0 = m.world({})
toe, ft = w0[ni['Bip01 R Toe0']][:3, 3], w0[ni['Bip01 R Foot']][:3, 3]
fwd = toe - ft; fwd[1] = 0; fwd /= np.linalg.norm(fwd)
# Skirt local frame in pelvis-local terms: z = forward
z = Rp.T @ fwd; z /= np.linalg.norm(z)
x = np.cross([0.0, 1.0, 0.0], z) if abs(z[1]) < 0.9 else np.cross([1.0, 0.0, 0.0], z); x /= np.linalg.norm(x)
y = np.cross(z, x); R = np.stack([x, y, z], 1)
q_local = matrix_quaternion(R); q_local = q_local / np.linalg.norm(q_local)
B_skirt = Bp.copy(); B_skirt[:3, :3] = Bp[:3, :3] @ R
ibm_skirt = np.linalg.inv(B_skirt)

# the new node
doc['nodes'].append({'name': 'Skirt', 'rotation': [float(v) for v in q_local]})
k_node = len(doc['nodes']) - 1
doc['nodes'][ni['Bip01 Pelvis']].setdefault('children', []).append(k_node)
joints.append(k_node); k_joint = len(joints) - 1
ibm_all = np.concatenate([IBM, ibm_skirt[None]]).transpose(0, 2, 1).reshape(-1, 16)
skin['inverseBindMatrices'] = g.append_accessor(ibm_all.astype(np.float32), 'MAT4')


def append_u16(values):
    values = np.ascontiguousarray(values, dtype=np.uint16)
    g.bin += b'\0' * (-len(g.bin) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': values.nbytes})
    g.bin += values.tobytes()
    doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': 5123,
                             'count': len(values), 'type': 'VEC4'})
    doc['buffers'][0]['byteLength'] = len(g.bin)
    return len(doc['accessors']) - 1


pel = w0[ni['Bip01 Pelvis']][:3, 3]; hip_y = pel[1] - 0.08
LEGS = ('Thigh', 'Calf', 'Foot', 'Toe0')
report = []
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at: continue
        X = g.accessor(at['POSITION']).astype(float); J = g.accessor(at['JOINTS_0']).astype(np.int64)
        Wt = g.accessor(at['WEIGHTS_0']).astype(float); Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-12)
        wp = np.where(J == jp, Wt, 0).sum(1)
        dom = np.array([jn[J[i][np.argmax(Wt[i])]] for i in range(len(X))])
        panel = (wp >= 0.45) & (X[:, 1] < hip_y)
        if not panel.any():
            # the same encoding on every skinned primitive (u16 joints, float weights): the LOD build merges the
            # shadow primitives and refuses mixed encodings (v5)
            at['JOINTS_0'] = append_u16(J); at['WEIGHTS_0'] = g.append_accessor(Wt.astype(np.float32), 'VEC4')
            continue
        leg = (wp < 1e-4) & np.array([any(f' {t}' in d for t in LEGS) for d in dom]) & (X[:, 1] < hip_y + 0.04)
        f = (X - pel) @ fwd; lat = X @ np.cross([0.0, 1.0, 0.0], fwd)
        e = np.ones(len(X))
        Lx, Ly, Lf = lat[leg], X[leg, 1], f[leg]
        for i in np.where(panel)[0]:
            near = (np.abs(Lx - lat[i]) < 0.035) & (np.abs(Ly - X[i, 1]) < 0.035)
            if f[i] > 1e-4:
                bound = max(0.0, Lf[near].max() if near.any() else 0.0) + a.clear
                fp = min(f[i], max(bound, a.s * f[i]))
            elif f[i] < -1e-4:
                bound = min(0.0, Lf[near].min() if near.any() else 0.0) - a.clear
                fp = max(f[i], min(bound, a.s * f[i]))
            else:
                fp = f[i]
            e[i] = fp / f[i] if abs(f[i]) > 1e-4 else 1.0
        lim = np.where(panel, np.minimum(wp, (1 - e) / (1 - a.s)), 0.0)
        tri = g.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
        ws = lim.copy()
        for _ in range(4):
            acc = np.zeros(len(X)); cnt = np.zeros(len(X))
            for c in range(3):
                for d in range(3):
                    if c != d:
                        np.add.at(acc, tri[:, c], ws[tri[:, d]]); np.add.at(cnt, tri[:, c], 1)
            mean = np.where(cnt > 0, acc / np.maximum(cnt, 1), ws)
            ws = np.where(panel, np.minimum(lim, 0.5 * (ws + mean)), 0.0)
        # vertices split at UV seams (same position) take one value, the smallest: the LOD1 build protects chart
        # borders and refuses a contact whose copies carry different skin weights (v5)
        _, grp = np.unique(np.round(X, 5), axis=0, return_inverse=True); grp = grp.ravel()
        gmin = np.full(grp.max() + 1, np.inf); np.minimum.at(gmin, grp, ws); ws = gmin[grp]
        moved = 0
        for i in np.where(ws > 1e-3)[0]:
            slot_p = np.where(J[i] == jp)[0]; rest = Wt[i, slot_p].sum() - ws[i]
            Wt[i, slot_p] = 0.0; Wt[i, slot_p[0]] = rest
            free = np.where(Wt[i] <= 1e-6)[0]
            free = free[free != slot_p[0]] if rest > 1e-6 else free
            if not len(free):
                s = np.argmin(np.where(np.arange(4) == slot_p[0], 9, Wt[i])); Wt[i, s] = 0.0; free = np.array([s])
            J[i, free[0]] = k_joint; Wt[i, free[0]] = ws[i]; moved += 1
        Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-12)
        at['JOINTS_0'] = append_u16(J); at['WEIGHTS_0'] = g.append_accessor(Wt.astype(np.float32), 'VEC4')
        eff = 1 - ws * (1 - a.s)
        report.append(f"{mesh.get('name')}: panel verts {int(panel.sum())}, weighted {moved}, effective scale "
                      f"p5 {np.percentile(eff[panel], 5):.2f} median {np.median(eff[panel]):.2f}")

dur = {an['name']: max(float(g.accessor(s['input']).max()) for s in an['samplers']) for an in doc['animations']}
for an in doc['animations']:
    if an['name'] not in ('Death', 'Dead'): continue
    T = dur[an['name']]; t = np.linspace(0, T, max(2, int(round(T * 30)) + 1))
    if an['name'] == 'Death':
        u = np.clip((t / T - a.u0) / (a.u1 - a.u0), 0, 1); k = u * u * (3 - 2 * u)
    else:
        k = np.ones(len(t))
    val = np.stack([np.ones(len(t)), np.ones(len(t)), 1 - k * (1 - a.s)], 1)
    an['samplers'].append({'input': g.append_accessor(t[:, None].astype(np.float32), 'SCALAR'),
                           'output': g.append_accessor(val.astype(np.float32), 'VEC3'), 'interpolation': 'LINEAR'})
    an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': k_node, 'path': 'scale'}})
g.write(Path(a.dst))
print('SKIRT', '; '.join(report), f'| S {a.s} u {a.u0}-{a.u1}')
