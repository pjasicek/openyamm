"""Body inside the flame cage: per clip and sampled frame (24 fps), skin the body primitive and the flame cage
(material FireElemental_Flame) of LOD0 in numpy and measure how far body vertices reach outside the cage's convex
hull (hull planes: max of n.x + d; > 0 is outside). Reports per clip the worst distance, the share of body vertices
outside by over 10 mm, and the joint the worst vertex follows.
Usage: cage_clear.py <glb> [--json out.json]"""
import json
import sys
import numpy as np
from scipy.spatial import ConvexHull
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb  # noqa: E402

args = sys.argv[1:]
out_json = None
if '--json' in args:
    i = args.index('--json'); out_json = args[i + 1]; args = args[:i] + args[i + 2:]
g = Glb(args[0]); d = g.doc; nodes = d['nodes']
parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}


def qm(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


node = next(n for n in nodes if 'skin' in n and 'mesh' in n)
skin = d['skins'][node['skin']]
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
jn = [nodes[j]['name'] for j in skin['joints']]
prims = d['meshes'][node['mesh']]['primitives']
mname = [d['materials'][p['material']]['name'] for p in prims]
body_p = prims[0]
flame_p = prims[next(i for i, m in enumerate(mname) if m.endswith('Flame'))]


def load(p):
    P = g.accessor(p['attributes']['POSITION'])
    return (np.c_[P, np.ones(len(P))], g.accessor(p['attributes']['JOINTS_0']).astype(int),
            g.accessor(p['attributes']['WEIGHTS_0']).astype(float))


body = load(body_p); flame = load(flame_p)


def skinned(prim, mats):
    Ph, J, Wt = prim
    out = np.zeros((len(Ph), 3))
    for k in range(4):
        out += Wt[:, k:k + 1] * np.einsum('nij,nj->ni', mats[J[:, k]], Ph)[:, :3]
    return out


report = {}
for anim in d['animations']:
    tracks = []
    for ch in anim['channels']:
        s = anim['samplers'][ch['sampler']]
        tracks.append((ch['target']['node'], ch['target']['path'], g.accessor(s['input']), g.accessor(s['output'])))
    dur = max(t[2][-1] for t in tracks)
    worst = (-1.0, 0.0, '', 0.0); shares = []
    for t in np.arange(0, dur + 1e-6, 1 / 24):
        trs = {i: [np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float),
                   np.array(n.get('scale', [1, 1, 1]), float)] for i, n in enumerate(nodes)}
        for ni, path, tt, vv in tracks:
            k = int(np.clip(np.searchsorted(tt, t - 1e-6), 0, len(tt) - 1))
            trs[ni][{'translation': 0, 'rotation': 1, 'scale': 2}[path]] = vv[k]
        W = {}

        def world(i):
            if i not in W:
                tr, r, sc = trs[i]
                M = np.eye(4); M[:3, :3] = qm(r) * sc; M[:3, 3] = tr
                W[i] = world(parent[i]) @ M if i in parent else M
            return W[i]
        mats = np.stack([world(j) @ ibm[k] for k, j in enumerate(skin['joints'])])
        F = skinned(flame, mats); B = skinned(body, mats)
        if np.ptp(F, axis=0).min() < 1e-3 or np.ptp(B, axis=0).max() < 1e-3:
            continue      # collapsed (Death's end): nothing to see
        hull = ConvexHull(F)
        dist = (B @ hull.equations[:, :3].T + hull.equations[:, 3]).max(1)
        shares.append(float((dist > 0.01).mean()))
        i = int(dist.argmax())
        if dist[i] > worst[0]:
            j = body[1][i][int(body[2][i].argmax())]
            worst = (float(dist[i]), float(t), jn[j], float(B[i][1]))
    report[anim['name']] = {'worst_outside_mm': round(worst[0] * 1000, 1), 'time_s': round(worst[1], 3),
                            'joint': worst[2], 'height_m': round(worst[3], 3),
                            'outside_share_max': round(max(shares) if shares else 0, 4)}
    print(f"{anim['name']:9s} worst outside {worst[0] * 1000:7.1f} mm at {worst[1]:.2f} s ({worst[2]}, y {worst[3]:.2f})"
          f"  share >10 mm max {100 * (max(shares) if shares else 0):.2f} %")
if out_json:
    json.dump(report, open(out_json, 'w'), indent=1)
