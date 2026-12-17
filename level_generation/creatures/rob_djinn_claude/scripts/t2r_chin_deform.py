"""T2R goatee split gate: deformation over every clip (linear blend skinning in numpy, all keyframe times of each clip,
at most --frames per clip). Per colour LOD (LOD0, LOD1):
- seam: each goatee rim duplicate against its cut-line vertex (bind distance = the lift): max change over all frames;
- cut-line edges (both corners on the cut line) and cap edges: max length ratio posed / bind (stretch), min (squash);
- frames where the clip shrinks the body (Dead, end of Death: BodyRoot scale 0.001) are skipped and counted;
- cap inside goatee per frame: cap vertices' signed distance to the posed goatee (vertex normals of the posed goatee):
  max over frames (negative = inside).
Usage: t2r_chin_deform.py <glb> <meta npz> [--frames 40] [--json out.json]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import t2r_goatee_split as S  # noqa: E402
import tp  # noqa: E402

g = Glb(sys.argv[1])
meta = np.load(sys.argv[2])
FR = int(sys.argv[sys.argv.index('--frames') + 1]) if '--frames' in sys.argv else 40
doc = g.doc
nodes = doc['nodes']
parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i


def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def local(i, over):
    n = nodes[i]
    if 'matrix' in n and i not in over:
        return np.array(n['matrix']).reshape(4, 4).T
    t = over.get(i, {}).get('translation', n.get('translation', [0, 0, 0]))
    r = over.get(i, {}).get('rotation', n.get('rotation', [0, 0, 0, 1]))
    s = over.get(i, {}).get('scale', n.get('scale', [1, 1, 1]))
    M = np.eye(4)
    M[:3, :3] = quat_mat(np.asarray(r, float) / np.linalg.norm(r)) * np.asarray(s, float)
    M[:3, 3] = t
    return M


def globals_(over):
    out = {}

    def gm(i):
        if i not in out:
            out[i] = (gm(parent[i]) if i in parent else np.eye(4)) @ local(i, over)
        return out[i]
    for i in range(len(nodes)):
        gm(i)
    return out


def sample(anim, t):
    over = {}
    for ch in anim['channels']:
        sm = anim['samplers'][ch['sampler']]
        ts = g.accessor(sm['input']).astype(float)
        vs = g.accessor(sm['output']).astype(float)
        if vs.ndim == 1:
            vs = vs[:, None]
        path = ch['target']['path']
        if path == 'weights':
            continue
        if sm.get('interpolation') == 'CUBICSPLINE':
            vs = vs.reshape(len(ts), 3, -1)[:, 1]
        k = int(np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 1))
        if k + 1 < len(ts) and sm.get('interpolation', 'LINEAR') != 'STEP':
            a = (t - ts[k]) / max(ts[k + 1] - ts[k], 1e-9)
            a = float(np.clip(a, 0, 1))
            v0, v1 = vs[k], vs[k + 1]
            if path == 'rotation':
                if v0 @ v1 < 0:
                    v1 = -v1
                v = v0 * (1 - a) + v1 * a
                v /= np.linalg.norm(v)
            else:
                v = v0 * (1 - a) + v1 * a
        else:
            v = vs[min(k, len(vs) - 1)] if t >= ts[0] else vs[0]
        over.setdefault(ch['target']['node'], {})[path] = v.tolist()
    return over


skin = doc['skins'][0]
joints = skin['joints']
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
HEAD = [nodes[j]["name"] for j in joints].index("B_Head")


def skin_mats(over):
    G = globals_(over)
    return np.stack([G[j] @ ibm[k] for k, j in enumerate(joints)])


def posed(pos, J, W, mats):
    M = np.einsum('vk,vkij->vij', W, mats[J])
    return np.einsum('vij,vj->vi', M[:, :3, :3], pos) + M[:, :3, 3]


names = [m['name'] for m in doc['meshes']]
levels = []
for lv, name in (('0', 'Body.002'), ('1', 'Body_LOD1')):
    pr = doc['meshes'][names.index(name)]['primitives'][0]
    at = pr['attributes']
    pos = g.accessor(at['POSITION']).astype(np.float64)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    J = g.accessor(at['JOINTS_0']).astype(np.int64)
    W = tp.weights_float(g.accessor(at['WEIGHTS_0']))
    if 'JOINTS_1' in at:
        J = np.concatenate([J, g.accessor(at['JOINTS_1']).astype(np.int64)], 1)
        W = np.concatenate([W, tp.weights_float(g.accessor(at['WEIGHTS_1']))], 1)
    W = W / np.maximum(W.sum(1, keepdims=True), 1e-12)
    Gf = meta[f'lod{lv}_G']
    c0 = int(meta[f'lod{lv}_cap_face_start'])
    rim_src, rim_dup = meta[f'lod{lv}_rim_src'], meta[f'lod{lv}_rim_dup']
    nv0 = int(rim_dup[0])
    cap = tri[c0:]
    goatee = tri[Gf]
    ce = np.unique(np.sort(np.concatenate([cap[:, [0, 1]], cap[:, [1, 2]], cap[:, [2, 0]]]), 1), axis=0)
    cut = ce[(ce < nv0).all(1)]
    gv = np.unique(goatee)
    capv = np.unique(cap[cap >= nv0])
    used = np.unique(np.r_[ce.ravel(), gv, rim_src, rim_dup])
    bind_seam = np.linalg.norm(pos[rim_dup] - pos[rim_src], axis=1)
    bind_ce = np.linalg.norm(pos[ce[:, 0]] - pos[ce[:, 1]], axis=1)
    bind_cut = np.linalg.norm(pos[cut[:, 0]] - pos[cut[:, 1]], axis=1)
    ge = np.unique(np.sort(np.concatenate([goatee[:, [0, 1]], goatee[:, [1, 2]], goatee[:, [2, 0]]]), 1), axis=0)
    bind_ge = np.linalg.norm(pos[ge[:, 0]] - pos[ge[:, 1]], axis=1)
    r = {'mesh': name, 'frames': 0, 'seam_change_max_mm': 0.0, 'cut_edge_stretch_max': 1.0, 'cut_edge_squash_min': 1.0,
         'cap_edge_stretch_max': 1.0, 'cap_edge_squash_min': 1.0, 'cap_signed_max_mm': -1e9, 'worst': {}}
    w_weld = S.weld_ids(pos)
    for anim in doc['animations']:
        times = np.unique(np.concatenate([g.accessor(anim['samplers'][c['sampler']]['input']).astype(float)
                                          for c in anim['channels']]))
        if len(times) > FR:
            times = times[np.linspace(0, len(times) - 1, FR).round().astype(int)]
        for t in times:
            mats = skin_mats(sample(anim, t))
            # Dead and the end of Death shrink BodyRoot (to 0.001): lengths are measured at the head joint's scale,
            # frames below half size are skipped and counted
            s = float(np.cbrt(abs(np.linalg.det(mats[HEAD, :3, :3]))))
            if s < 0.5:
                r["skipped_shrunk_frames"] = r.get("skipped_shrunk_frames", 0) + 1
                continue
            P = pos.copy()
            P[used] = posed(pos[used], J[used], W[used], mats)
            seam = np.abs(np.linalg.norm(P[rim_dup] - P[rim_src], axis=1) / s - bind_seam).max() * 1000
            rc = np.linalg.norm(P[ce[:, 0]] - P[ce[:, 1]], axis=1) / s / bind_ce
            rg = np.linalg.norm(P[ge[:, 0]] - P[ge[:, 1]], axis=1) / s / bind_ge
            rcut = np.linalg.norm(P[cut[:, 0]] - P[cut[:, 1]], axis=1) / s / bind_cut if len(cut) else np.ones(1)
            # posed goatee normals (welded over the goatee faces)
            nrm = np.zeros_like(P)
            fn = np.cross(P[goatee[:, 1]] - P[goatee[:, 0]], P[goatee[:, 2]] - P[goatee[:, 0]])
            acc = np.zeros((w_weld.max() + 1, 3))
            for k in range(3):
                np.add.at(acc, w_weld[goatee[:, k]], fn)
            nrm[gv] = acc[w_weld[gv]]
            sd, _ = S.signed_distance(P[capv], P, nrm, goatee)
            sd = sd / s
            r['frames'] += 1
            if seam > r['seam_change_max_mm']:
                r['seam_change_max_mm'] = float(seam)
                r['worst']['seam'] = f"{anim['name']} t={t:.3f}"
            r['cut_edge_stretch_max'] = max(r['cut_edge_stretch_max'], float(rcut.max()))
            r['cut_edge_squash_min'] = min(r['cut_edge_squash_min'], float(rcut.min()))
            r['cap_edge_stretch_max'] = max(r['cap_edge_stretch_max'], float(rc.max()))
            r['cap_edge_squash_min'] = min(r['cap_edge_squash_min'], float(rc.min()))
            r["goatee_edge_stretch_max"] = max(r.get("goatee_edge_stretch_max", 1.0), float(rg.max()))
            big = bind_ce > 0.003
            r["cap_edge_stretch_max_over_3mm"] = max(r.get("cap_edge_stretch_max_over_3mm", 1.0), float(rc[big].max()))
            r["cap_edge_squash_min_over_3mm"] = min(r.get("cap_edge_squash_min_over_3mm", 1.0), float(rc[big].min()))
            r["cap_edge_change_max_mm"] = max(r.get("cap_edge_change_max_mm", 0.0), float((np.abs(rc - 1) * bind_ce).max() * 1000))
            r["goatee_edge_change_max_mm"] = max(r.get("goatee_edge_change_max_mm", 0.0), float((np.abs(rg - 1) * bind_ge).max() * 1000))
            r["goatee_edge_squash_min"] = min(r.get("goatee_edge_squash_min", 1.0), float(rg.min()))
            if sd.max() * 1000 > r['cap_signed_max_mm']:
                r['cap_signed_max_mm'] = float(sd.max() * 1000)
                r['worst']['cap'] = f"{anim['name']} t={t:.3f}"
    r['lift_bind_mm'] = float(bind_seam.mean() * 1000)
    levels.append(r)
out = {'clips': [a['name'] for a in doc['animations']], 'levels': levels}
print(json.dumps(out, indent=1))
if '--json' in sys.argv:
    Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps(out, indent=1) + '\n')
