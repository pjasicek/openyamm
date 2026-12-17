"""Right fist on the pickaxe haft (brief decision 5): per finger chain (thumb 0 .. little 4) the curl c that closes the
mirrored fist (solved by the base on a 3 cm handle) onto the haft: each joint of the chain turned by c x its own
rest->fist rotation further (rig_c.py curl_rot), bisection so the chain's closest vertex sits TARGET off the haft
surface (Standing t=0; the fist is the same pose in every clip). Writes the curl json for rig_c.py --curl.
Usage: grip_c.py <glb (rig_c without curl, spliced)> <pickaxe glb> <out json>"""
import json
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

SRC, PICK, OUT = sys.argv[1:4]
TARGET, R_HAFT = 0.002, 0.0206
g = Glb(SRC)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pk = Glb(PICK)
pp = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
near = pp[np.linalg.norm(pp, axis=1) < 0.15]
c0 = near - near.mean(0)
axis = np.linalg.eigh(c0.T @ c0)[1][:, -1]
ax0 = near.mean(0)
dom = np.concatenate([p['joints'][np.arange(len(p['joints'])), np.argmax(p['weights'], 1)] for p in m.primitives])
domn = np.array([jn[k] for k in dom])
rest_q = {n: np.array(g.json['nodes'][ni[n]].get('rotation', [0, 0, 0, 1.0])) for n in names
          if n and n.startswith('B_R_Finger')}


def curl(q_fist, q_rest, c):
    Rr, Rf = quaternion_matrix(q_rest), quaternion_matrix(q_fist)
    D = Rf @ Rr.T
    ang = np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))
    if ang < 1e-6:
        return q_fist
    w = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / (2 * np.sin(ang))
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    a2 = ang * c
    return matrix_quaternion((np.eye(3) + np.sin(a2) * K + (1 - np.cos(a2)) * K @ K) @ Rf)


base = m.sample('Standing', 0.0)


def clearance(chain, c):
    loc = {k: [x.copy() for x in v] for k, v in base.items()}
    for n in rest_q:
        if n.replace('B_R_Finger', '')[:1] != chain:
            continue
        j = ni[n]
        tr, q, sc = loc.get(j, m.rest[j])
        loc[j] = [tr, curl(q / np.linalg.norm(q), rest_q[n], c), sc]
    W = m.world(loc)
    pts = np.concatenate([p for p, _ in m.skinned_positions(W)])
    mask = np.array([n.startswith(f'B_R_Finger{chain}') for n in domn])
    Si = np.linalg.inv(W[ni['Sword_R']])
    f = pts[mask] @ Si[:3, :3].T + Si[:3, 3] - ax0
    return float((np.linalg.norm(f - np.outer(f @ axis, axis), axis=1) - R_HAFT).min())


rep, curls = {}, {}
for chain in '01234':
    lo, hi = -0.5, 1.2
    c_lo, c_hi = clearance(chain, lo), clearance(chain, hi)
    before = clearance(chain, 0.0)
    if (c_lo - TARGET) * (c_hi - TARGET) > 0:
        best = min(np.linspace(lo, hi, 37), key=lambda c: abs(clearance(chain, c) - TARGET))
    else:
        for _ in range(24):
            mid = 0.5 * (lo + hi)
            if (clearance(chain, mid) - TARGET) * (c_lo - TARGET) > 0:
                lo, c_lo = mid, clearance(chain, mid)
            else:
                hi = mid
        best = 0.5 * (lo + hi)
    curls[chain] = round(float(best), 3)
    rep[chain] = {'curl': curls[chain], 'clearance_before_cm': round(before * 100, 2),
                  'clearance_after_cm': round(clearance(chain, best) * 100, 2)}
    print(chain, rep[chain], flush=True)
json.dump(curls, open(OUT, 'w'), indent=1)
json.dump(rep, open(OUT.replace('.json', '_report.json'), 'w'), indent=1)
