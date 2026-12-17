"""Tier C gates on a runtime GLB with the pickaxe attachment, every clip at FPS (default 96 = half frames of the 48 fps
viewer):
- prop_body_cm: pickaxe points farther than GRIP_EXCL from the grip inside the mesh (every primitive, the right
  forearm/hand/finger vertices excluded); inside = behind the nearest posed vertex's normal, within 6 cm;
- prop_floor_cm: the pickaxe's lowest point below the floor (y < 0);
- boot_poke_cm: left leg vertices below the boot top (bind y < BOOT_TOP, dominant left thigh/calf/foot/toe joint) in
  front of the nearest boot vertex's normal (outside the boot);
- helmet_poke_cm: head vertices above the goggles' line (bind y > 1.69) in front of the nearest helmet dome vertex's normal;
- soles: per frame the lowest point of the right foot and of the boot sole; min/max over the clip; the base's left
  foot (base GLB) for comparison;
- grip: right finger chains' clearance to the haft surface (cm; negative = into the haft), min and max over the clip.
Usage: gates_c.py <glb> <pickaxe glb> <base glb> <out json> [--fps 96]"""
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

SRC, PICK, BASE, OUT = sys.argv[1:5]
FPS = float(sys.argv[sys.argv.index('--fps') + 1]) if '--fps' in sys.argv else 96.0
GRIP_EXCL, BOOT_TOP, R_HAFT = 0.09, 0.43, 0.0206
g = Glb(SRC)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pk = Glb(PICK)
pp_all = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
pp = pp_all[np.linalg.norm(pp_all, axis=1) > GRIP_EXCL]
near = pp_all[np.linalg.norm(pp_all, axis=1) < 0.15]
c = near - near.mean(0)
axis = np.linalg.eigh(c.T @ c)[1][:, -1]
ax0 = near.mean(0)
prim_of = np.concatenate([np.full(len(p['positions']), k) for k, p in enumerate(m.primitives)])
dom = np.concatenate([p['joints'][np.arange(len(p['joints'])), np.argmax(p['weights'], 1)] for p in m.primitives])
domn = np.array([jn[k] for k in dom])
bindpos = np.concatenate([p['positions'] for p in m.primitives])
low_r = np.array([n.startswith('B_R_') and any(a in n for a in ('Forearm', 'Hand', 'Finger')) for n in domn])
leg_l = np.array([n.startswith('B_L_') and any(a in n for a in ('Thigh', 'Calf', 'Foot', 'Toe')) for n in domn])
# parts primitive (index 2): boot = verts below 0.5 m, helmet dome = above the brim
parts = prim_of == 2
boot = parts & (bindpos[:, 1] < 0.5)
# the boot's outer surface only (its inner wall faces the leg): bind normals pointing away from the boot's axis
_pr = m.primitives[2]
_bn = np.zeros_like(_pr['positions'])
_fn = np.cross(_pr['positions'][_pr['triangles'][:, 1]] - _pr['positions'][_pr['triangles'][:, 0]],
               _pr['positions'][_pr['triangles'][:, 2]] - _pr['positions'][_pr['triangles'][:, 0]])
for _k in range(3):
    np.add.at(_bn, _pr['triangles'][:, _k], _fn)
_off = int((prim_of < 2).sum())
_bc = bindpos[boot].mean(0)
_rad = bindpos[_off:] - _bc
_rad[:, 1] = 0
_outer = np.einsum('ij,ij->i', _bn, _rad) > 0
boot = boot & np.concatenate([np.zeros(_off, bool), _outer])
# the helmet's steel (parts_v1.npz part 10) above the brim, matched by bind position (band and goggles excluded)
_pv = np.load('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/tier_c/work/parts_v1.npz')
_hv = np.unique(_pv['tri'][_pv['part'] == 10])
_dd, _ = cKDTree(_pv['vpos'][_hv]).query(bindpos)
helm_dome = parts & (_dd < 1e-4) & (bindpos[:, 1] > 1.675)
leg_in = leg_l & (prim_of == 0) & (bindpos[:, 1] < BOOT_TOP)
head_top = (prim_of == 1) & (bindpos[:, 1] > 1.69)
r_foot = np.array([n in ('B_R_Foot', 'B_R_Toe0') for n in domn]) & (prim_of == 0)
sole = boot & (bindpos[:, 1] < 0.02)
chains = {k: np.array([n.startswith(f'B_R_Finger{k}') for n in domn]) for k in '01234'}
sock = ni['Sword_R']
bm = Model(Glb(BASE))
bnames = [n.get('name') for n in bm.glb.json['nodes']]
bjn = [bnames[j] for j in bm.joints]
bp = bm.primitives[0]
bdom = np.array([bjn[k] for k in bp['joints'][np.arange(len(bp['joints'])), np.argmax(bp['weights'], 1)]])
bl_foot = np.isin(bdom, ['B_L_Foot', 'B_L_Toe0'])


def posed(W):
    sk = m.skinned_positions(W)
    pts = np.concatenate([p for p, _ in sk])
    nrm = np.zeros_like(pts)
    off = 0
    for p, t in sk:
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        for k in range(3):
            np.add.at(nrm, t[:, k] + off, fn)
        off += len(p)
    return pts, nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)


def inside_depth(q, pts, nrm, mask):
    tree = cKDTree(pts[mask])
    d, i = tree.query(q)
    sd = np.einsum('ij,ij->i', q - pts[mask][i], nrm[mask][i])
    ins = (sd < 0) & (d < 0.06)
    return float((-sd[ins]).max()) if ins.any() else 0.0


def outside(q, pts, nrm, mask):
    tree = cKDTree(pts[mask])
    d, i = tree.query(q)
    sd = np.einsum('ij,ij->i', q - pts[mask][i], nrm[mask][i])
    return float(sd.max()) if len(sd) else 0.0


rep = {'fps': FPS}
for clip in m.clips:
    dur = m.clip_times(clip)[-1]
    times = np.arange(0, dur + 1e-9, 1 / FPS)
    r = {'prop_body_cm': 0.0, 'prop_body_t': 0.0, 'prop_floor_cm': 0.0, 'boot_poke_cm': 0.0, 'helmet_poke_cm': 0.0,
         'r_foot_min_cm': [9e9, -9e9], 'boot_sole_cm': [9e9, -9e9], 'base_l_foot_cm': [9e9, -9e9],
         'grip_cm': {k: [9e9, -9e9] for k in chains}}
    for t in times:
        W = m.world(m.sample(clip, float(t)))
        pts, nrm = posed(W)
        S = W[sock]
        q = pp @ S[:3, :3].T + S[:3, 3]
        d = inside_depth(q, pts, nrm, ~low_r)
        if d > r['prop_body_cm'] / 100:
            r['prop_body_cm'], r['prop_body_t'] = round(d * 100, 2), round(float(t), 3)
        qa = pp_all @ S[:3, :3].T + S[:3, 3]
        r['prop_floor_cm'] = max(r['prop_floor_cm'], round(float(max(0.0, -qa[:, 1].min())) * 100, 2))
        r['boot_poke_cm'] = max(r['boot_poke_cm'], round(max(0.0, outside(pts[leg_in], pts, nrm, boot)) * 100, 2))
        r['helmet_poke_cm'] = max(r['helmet_poke_cm'], round(max(0.0, outside(pts[head_top], pts, nrm, helm_dome)) * 100, 2))
        for key, mask in (('r_foot_min_cm', r_foot), ('boot_sole_cm', sole)):
            y = float(pts[mask][:, 1].min()) * 100
            r[key] = [min(r[key][0], y), max(r[key][1], y)]
        bw = bm.world(bm.sample(clip, float(t))) if clip in bm.clips else None
        if bw is not None:
            y = float(bm.skinned_positions(bw)[0][0][bl_foot][:, 1].min()) * 100
            r['base_l_foot_cm'] = [min(r['base_l_foot_cm'][0], y), max(r['base_l_foot_cm'][1], y)]
        # grip: finger vertices in the socket frame, distance to the haft axis minus the radius
        Si = np.linalg.inv(S)
        for k, mask in chains.items():
            f = pts[mask] @ Si[:3, :3].T + Si[:3, 3] - ax0
            dist = np.linalg.norm(f - np.outer(f @ axis, axis), axis=1) - R_HAFT
            v = float(dist.min()) * 100
            r['grip_cm'][k] = [min(r['grip_cm'][k][0], v), max(r['grip_cm'][k][1], v)]
    for key in ('r_foot_min_cm', 'boot_sole_cm', 'base_l_foot_cm'):
        r[key] = [round(x, 2) for x in r[key]]
    r['grip_cm'] = {k: [round(x, 2) for x in v] for k, v in r['grip_cm'].items()}
    rep[clip] = r
    print(clip, json.dumps(r), flush=True)
json.dump(rep, open(OUT, 'w'), indent=1)
