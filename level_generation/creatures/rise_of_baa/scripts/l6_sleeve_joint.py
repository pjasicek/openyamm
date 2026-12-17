#!/usr/bin/env python3
"""Lane L6 (servant grip): keep a bell sleeve as it was when the hand is turned onto the staff.

The servant's sleeve flaps are about half weighted on B_<s>_Hand, so the constant hand post-rotation R
(l6_hand_turn.py) would swing the whole sleeve round the staff. This adds a joint B_<s>_HandSleeve, a child of the
hand with the constant local rotation R^-1 (no translation, no keys) and the hand's inverse bind: its world is the
hand's world before the turn, so a vertex that moves its hand weight onto it deforms exactly as before the fix in every
clip. The sleeve vertices are the hand-weighted LOD0 vertices outside the hand's own skin (the hand skin is the
small-triangle connected part of the hand-weighted skin, as in l6_finger_fit.py).

  fit <body glb> <side L|R> <turn json> <out json>
      body: any build before or after the finger fit (LOD0 positions and the hand weights are read); turn json: the
      l6_hand_turn.py fix ("post_rotation"). Writes the spec: joint, parent, rotation, "points" (LOD0 bind positions of
      every hand-weighted vertex) and "sleeve" (1 = sleeve point).
  apply <in glb> <out glb> <spec json>
      Adds the joint if it is missing (node, parent's child, appended to every skin with the parent, inverse bind =
      the parent's), or checks it if present (same parent, rotation 1e-6). On every mesh (LODs, shadows) a vertex with
      weight on the hand whose nearest spec point is a sleeve point moves that weight onto the joint (a vertex
      already moved has none left: an input already fixed gives the same bytes). Prints the vertices moved per mesh."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402


def fit(body, side, turn_path, out):
    g = Glb(body)
    m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    jn = [names[j] for j in m.joints]
    hand = f'B_{side}_Hand'
    hk = jn.index(hand)
    p = next(pr for pr in m.primitives if pr['skinned'])
    X, J, Wt = p['positions'], p['joints'], p['weights']
    group = [k for k, n in enumerate(jn) if n == hand or n.startswith(f'B_{side}_Finger')]
    wg = np.where(np.isin(J, group), Wt, 0).sum(1)
    _, inv = np.unique(np.round(X / 1e-4).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.ravel()
    nU = inv.max() + 1
    UX = np.zeros((nU, 3))
    UX[inv] = X
    T = inv[p['triangles'][(wg[p['triangles']] > 0).all(1)]]
    area = 0.5 * np.linalg.norm(np.cross(UX[T[:, 1]] - UX[T[:, 0]], UX[T[:, 2]] - UX[T[:, 0]]), axis=1)
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nU, nU)), directed=False)
    skin = min(set(lab[T[:, 0]]), key=lambda c: area[lab[T[:, 0]] == c].mean())
    inskin = np.zeros(nU, bool)
    inskin[np.unique(T[lab[T[:, 0]] == skin].ravel())] = True
    sel = np.flatnonzero(np.where(J == hk, Wt, 0).sum(1) > 0)
    sleeve = ~inskin[inv[sel]]
    R = json.loads(Path(turn_path).read_text())['post_rotation']
    spec = {'about': 'l6_sleeve_joint.py: the sleeve keeps the hand pose before the turn',
            'joint': f'B_{side}_HandSleeve', 'parent': hand,
            'rotation': [-R[0], -R[1], -R[2], R[3]],
            'points': X[sel].round(6).tolist(), 'sleeve': sleeve.astype(int).tolist()}
    Path(out).write_text(json.dumps(spec) + '\n')
    print(f'WROTE {out}: {len(sel)} hand-weighted LOD0 vertices, {int(sleeve.sum())} sleeve')


def put(g, acc_index, values):
    doc = g.json
    acc = doc['accessors'][acc_index]
    view = doc['bufferViews'][acc['bufferView']]
    dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16}[acc['componentType']]
    comps = values.shape[1] if values.ndim > 1 else 1
    if view.get('byteStride', 0) not in (0, np.dtype(dt).itemsize * comps):
        raise SystemExit(f'accessor {acc_index} is interleaved')
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    data = np.ascontiguousarray(values, dt).tobytes()
    g.bin[start:start + len(data)] = data
    if 'min' in acc:
        acc['min'] = np.asarray(values, dt).reshape(len(values), -1).min(0).tolist()
        acc['max'] = np.asarray(values, dt).reshape(len(values), -1).max(0).tolist()


def apply(src, dst, spec_path):
    spec = json.loads(Path(spec_path).read_text())
    g = Glb(src)
    doc = g.json
    names = [n.get('name') for n in doc['nodes']]
    ni = {n: i for i, n in enumerate(names)}
    par = ni[spec['parent']]
    rot = [float(x) for x in spec['rotation']]
    if spec['joint'] in ni:
        j = ni[spec['joint']]
        node = doc['nodes'][j]
        q = np.asarray(node.get('rotation', [0, 0, 0, 1]), float)
        if j not in doc['nodes'][par].get('children', []) or min(np.abs(q - rot).max(), np.abs(q + rot).max()) > 1e-6:
            raise SystemExit(f'{spec["joint"]} exists but is not the expected joint; nothing written')
        print(spec['joint'], 'present')
    else:
        doc['nodes'].append({'name': spec['joint'], 'rotation': rot})
        j = len(doc['nodes']) - 1
        doc['nodes'][par].setdefault('children', []).append(j)
        print(spec['joint'], 'added as node', j)
    for sk in doc.get('skins', []):
        if par not in sk['joints'] or j in sk['joints']:
            continue
        IB = g.accessor(sk['inverseBindMatrices']).astype(np.float32).reshape(-1, 16)
        IB = np.vstack([IB, IB[sk['joints'].index(par)]])
        sk['joints'].append(j)
        sk['inverseBindMatrices'] = g.append_accessor(IB, 'MAT4')
    tree = cKDTree(np.asarray(spec['points'], float))
    flag = np.asarray(spec['sleeve'], bool)
    done = set()
    for mi, mesh in enumerate(doc['meshes']):
        skin_nodes = [n for n in doc['nodes'] if n.get('mesh') == mi and 'skin' in n]
        sk = doc['skins'][skin_nodes[0]['skin']] if skin_nodes else doc['skins'][0]
        hk, sk_j = sk['joints'].index(par), sk['joints'].index(j)
        for pr in mesh['primitives']:
            at = pr['attributes']
            if 'JOINTS_0' not in at or 'WEIGHTS_0' not in at:
                continue
            key = (at['JOINTS_0'], at['WEIGHTS_0'])
            if key in done:
                continue
            done.add(key)
            P = g.accessor(at['POSITION']).astype(float)
            Jx = g.accessor(at['JOINTS_0']).astype(np.int64)
            Wx = g.accessor(at['WEIGHTS_0']).astype(float)
            rows = np.flatnonzero(((Jx == hk) & (Wx > 0)).any(1))
            if len(rows) == 0:
                print(f'  {mesh["name"]}: 0 sleeve vertices moved')
                continue
            _, nn = tree.query(P[rows])
            mv = rows[flag[nn]]
            for r in mv:
                infl = {}
                for jj, ww in zip(Jx[r], Wx[r]):
                    if ww > 0:
                        jj = sk_j if jj == hk else int(jj)
                        infl[jj] = infl.get(jj, 0) + ww
                top = sorted(infl.items(), key=lambda x: (-x[1], x[0]))
                Jx[r] = [k for k, _ in top] + [0] * (4 - len(top))
                Wx[r] = [w for _, w in top] + [0.0] * (4 - len(top))
            if len(mv):
                if Jx.max() > {5121: 255, 5123: 65535}[doc['accessors'][at['JOINTS_0']]['componentType']]:
                    raise SystemExit('joint index does not fit JOINTS_0')
                put(g, at['JOINTS_0'], Jx)
                put(g, at['WEIGHTS_0'], Wx)
            print(f'  {mesh["name"]}: {len(mv)} sleeve vertices moved')
    g.write(dst)
    print('WROTE', dst)


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        fit(*sys.argv[2:6])
    elif sys.argv[1] == 'apply':
        apply(*sys.argv[2:5])
    else:
        raise SystemExit(__doc__)
