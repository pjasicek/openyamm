"""Tassets that copy the body under them (plate woman, 2026-12-11; the playbook's "armour copies the skin under it"):
the tasset pieces (the skirt parts of skirt_gate_pw.py) came from the rig weighted their own way: A's and C's mostly to
the pelvis and spine, B's to both thighs equally (0.47 each, so a side plate followed the mean of the two legs). A
raised thigh then came through their lower parts (skirt gate v2: B 2.8 cm in Running and 2.3 cm in AttackMelee; A
2.9 cm through the slit beside the front flap in Walking).

Each tasset vertex takes the weights of the body under it: the inverse-distance mean (squared, +5 mm) of its K nearest
body vertices of the hips and legs (every vertex outside the skirt weighted >= 95 % to Pelvis, Spine, Thigh or Calf
joints, from 15 cm below the hem to the skirt's top), blended in by height: b = smoothstep(F0, F1, f), f = 0 at the
skirt's top and 1 at its hem (rest), so the belt keeps its own weights and the plates ride on the hips and thighs.
The result is then smoothed over each piece's edges (ROUNDS of neighbour means) so a plate bends rather than tears
where its nearest body changes from one leg to the other. The four largest weights are kept. Only the LOD0 primitives
exist at this stage of the build (before prepare).
Usage: tasset_follow.py <in glb> <out glb> <tier a|b|c> [--k 8] [--f0 0.1] [--f1 0.45] [--rounds 3] [--lift 0.8256]"""
import argparse, re, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('tier')
ap.add_argument('--k', type=int, default=8); ap.add_argument('--f0', type=float, default=0.1)
ap.add_argument('--f1', type=float, default=0.45); ap.add_argument('--rounds', type=int, default=3)
ap.add_argument('--lift', type=float, default=0.8256)
ap.add_argument('--near', action='append', default=[], help='x,y,z (glTF rest, m; repeatable): only skirt vertices '
                'near these points take the body weights (full within --radius, fading out by 2x --radius)')
ap.add_argument('--radius', type=float, default=0.05)
ap.add_argument('--side-thigh', type=float, default=0.0, help='with --near: instead of the body under it, hand this '
                'share of the vertex weight to the thigh joint on its own side (by rest x)')
a = ap.parse_args()
NEAR = np.array([[float(v) for v in s.split(',')] for s in a.near]) if a.near else None
HERE = Path(__file__).resolve().parents[1]
SKIRT = {'a': [6, 7], 'b': [15], 'c': [23]}[a.tier]
d = np.load(HERE / f'work/head_tris_{a.tier}.npz')
bc = d['p'].mean(1); tree = cKDTree(np.c_[bc[:, 0], bc[:, 2] + a.lift, -bc[:, 1]])
g = Glb(a.src); doc = g.json
names = [n.get('name') for n in doc['nodes']]
skin = doc['skins'][0]; sj = [names[j] for j in skin['joints']]
legjoints = [i for i, n in enumerate(sj) if any(k in n for k in ('Pelvis', 'Spine', 'Thigh', 'Calf'))]


def add_int_accessor(values, ctype):
    """joints in the source's own component type (5121 uint8 or 5123 uint16): build_actor_lods.py merges the shadow
    from every LOD0 primitive and refuses mixed encodings"""
    values = np.ascontiguousarray(values, dtype={5121: np.uint8, 5123: np.uint16}[ctype])
    g.bin += b'\0' * (-len(g.bin) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': values.nbytes})
    g.bin += values.tobytes()
    doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': ctype, 'count': len(values),
                             'type': 'VEC4'})
    doc['buffers'][0]['byteLength'] = len(g.bin)
    return len(doc['accessors']) - 1


prims = []
for node in doc['nodes']:
    if 'mesh' not in node or 'skin' not in node: continue
    mesh = doc['meshes'][node['mesh']]
    f = re.search(r'LOD(\d)', mesh.get('name') or node.get('name') or '', re.I)
    if f and f.group(1) != '0': continue
    for pr in mesh['primitives']:
        if pr.get('mode', 4) != 4 or 'JOINTS_0' not in pr['attributes']: continue
        X = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
        T = g.accessor(pr['indices']).astype(np.int64).reshape(-1, 3)
        J = g.accessor(pr['attributes']['JOINTS_0']).astype(np.int64)
        Wt = g.accessor(pr['attributes']['WEIGHTS_0']).astype(np.float64)
        Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-12)
        dense = np.zeros((len(X), len(sj)))
        np.add.at(dense, (np.repeat(np.arange(len(X)), 4), J.ravel()), Wt.ravel())
        dist, idx = tree.query(X[T].mean(1)); part = d['part'][idx]; part[dist > 0.003] = -1
        sk = np.isin(part, SKIRT)
        prims.append(dict(pr=pr, X=X, T=T, J=J, Wt=Wt, dense=dense, sv=np.unique(T[sk]), ST=T[sk]))
ally = np.concatenate([p['X'][p['sv'], 1] for p in prims if len(p['sv'])])
ytop, ybot = ally.max(), ally.min()
# the body under the skirt: hip and leg vertices outside the skirt
BX, BW = [], []
for p in prims:
    body = np.ones(len(p['X']), bool); body[p['sv']] = False
    body &= p['dense'][:, legjoints].sum(1) >= 0.95
    body &= (p['X'][:, 1] > ybot - 0.15) & (p['X'][:, 1] < ytop)
    BX.append(p['X'][body]); BW.append(p['dense'][body])
BX, BW = np.concatenate(BX), np.concatenate(BW); btree = cKDTree(BX)
total, change = 0, []
for p in prims:
    sv = p['sv']
    if not len(sv): continue
    dense, X = p['dense'], p['X']
    dd, ii = btree.query(X[sv], k=a.k)
    w = 1 / (dd + 0.005) ** 2; w /= w.sum(1, keepdims=True)
    copied = np.einsum('vk,vkj->vj', w, BW[ii])
    f = np.clip((ytop - X[sv, 1]) / (ytop - ybot), 0, 1)
    u = np.clip((f - a.f0) / (a.f1 - a.f0), 0, 1); b = u * u * (3 - 2 * u)
    if NEAR is not None:   # a local fix (A's slit beside the front flap): fade out away from the given points
        dn = np.min(np.linalg.norm(X[sv][:, None, :] - NEAR[None], axis=2), axis=1)
        q = np.clip(2 - dn / a.radius, 0, 1); b = b * q * q * (3 - 2 * q)
        if a.side_thigh > 0:
            ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
            th = [i for i, n in enumerate(sj) if n.endswith('Thigh')]
            tx = {i: np.linalg.inv(ibm[i])[0, 3] for i in th}
            copied = np.zeros_like(dense[sv])
            for k_, v in enumerate(sv):
                j = min(th, key=lambda i: abs(tx[i] - X[v, 0]) if np.sign(tx[i]) == np.sign(X[v, 0]) else 9)
                copied[k_, j] = 1.0
            b = b * a.side_thigh
    new =dense[sv] * (1 - b[:, None]) + copied * b[:, None]
    # neighbour means over the skirt's own edges
    loc = {v: i for i, v in enumerate(sv)}
    E = np.unique(np.sort(np.concatenate([p['ST'][:, [0, 1]], p['ST'][:, [1, 2]], p['ST'][:, [2, 0]]]), 1), axis=0)
    e0 = np.array([loc[v] for v in E[:, 0]]); e1 = np.array([loc[v] for v in E[:, 1]])
    for _ in range(a.rounds):
        acc = new.copy(); cnt = np.ones(len(sv))
        np.add.at(acc, e0, new[e1]); np.add.at(acc, e1, new[e0])
        np.add.at(cnt, e0, 1); np.add.at(cnt, e1, 1)
        new = acc / cnt[:, None]
    change.append(np.abs(new - dense[sv]).sum(1) / 2); total += len(sv)
    top = np.argsort(-new, axis=1)[:, :4]
    nj = p['J'].copy(); nw = p['Wt'].copy()
    nj[sv] = top; nw[sv] = np.take_along_axis(new, top, 1)
    nw[sv] /= np.maximum(nw[sv].sum(1, keepdims=True), 1e-12)
    p['pr']['attributes']['JOINTS_0'] = add_int_accessor(nj, doc['accessors'][p['pr']['attributes']['JOINTS_0']]['componentType'])
    p['pr']['attributes']['WEIGHTS_0'] = g.append_accessor(nw.astype(np.float32), 'VEC4')
ch = np.concatenate(change) if change else np.zeros(1)
print(f'TASSETS {a.tier}: {total} skirt vertices copy the body under them ({len(BX)} hip and leg vertices); '
      f'weight changed mean {ch.mean():.2f} max {ch.max():.2f}; skirt rest height {ybot:.3f}..{ytop:.3f} m')
g.write(a.dst); print('WROTE', a.dst)
