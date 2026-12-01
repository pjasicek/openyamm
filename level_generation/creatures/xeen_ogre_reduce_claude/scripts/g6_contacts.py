"""G6 contacts: per frame of each action, how deep the forearms, hands (with fingers) and the sword blade go into the
rest of the body (torso, hips, legs, armour; the arm's own side excluded). Inside test: closest point on the posed
body BVH and its face normal; a sample is inside if it lies behind the closest face within a 45 deg cone of its normal
((p - closest) . normal < -0.7 |p - closest|, within 5 cm); a plain sign test flagged points beside thin belts. Sword: points along the
handle axis (work/grip_pose.json, hand-local) from the guard (+6 cm) to the tip (+85 cm), blade on the axis' positive
side. Prints per action the worst depth (cm) and frame for each part, and writes work/g6_contacts.json.
Args: -- <blend> action [action ...]"""
import bpy, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
blend, acts = a[0], a[1:]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
# giant: a hook in each fist (work/hooks.json, add_hooks.py): its centreline (work/hook_dims.json) in hand space
# ogre: no props (the hook samples are skipped without work/hooks.json)
HOOKPTS = {}
if os.path.exists(os.path.join(HERE, 'work', 'hooks.json')):
    HK = json.load(open(os.path.join(HERE, 'work', 'hooks.json')))
    HCL = json.load(open(os.path.join(HERE, 'work', 'hook_dims.json')))['centreline']
    from mathutils import Matrix as _Mx
    HOOKPTS = {s_: [(_Mx(HK[s_]['prop_to_hand']) @ Vector(p_)) for p_ in HCL] for s_ in 'RL'}
G = None
names = [g.name for g in body.vertex_groups]
nv = len(me.vertices)
Wt = np.zeros((nv, len(names)))
for v in me.vertices:
    for e in v.groups:
        Wt[v.index, e.group] = e.weight
col = {n: i for i, n in enumerate(names)}
def part(side, keys):
    return Wt[:, [col[n] for n in names if n.startswith(f'B_{side}_') and any(k in n for k in keys)]].sum(1)
PARTS = {}
for s in ('L', 'R'):
    PARTS[f'{s}_forearm'] = part(s, ('Forearm',)) > 0.5
    PARTS[f'{s}_hand'] = part(s, ('Hand', 'Finger')) > 0.5
    PARTS[f'{s}_arm_all'] = part(s, ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger')) > 0.2
faces = [tuple(p.vertices) for p in me.polygons]
PIECE = np.zeros(nv, np.int32); me.attributes['garment'].data.foreach_get('value', PIECE)   # natm: reports the garment hit
PC = np.zeros(nv, np.int32); me.attributes['piece'].data.foreach_get('value', PC)
REST = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
# sorceress: P00 (skin, gloves, boots) is closed; the panels, caps, girdle and hair are open/rigid shells: proximity
SHEET = np.zeros(nv, bool)
# ogre: the skin under the fur tunic is deleted (reduce_rigged.py), so skin + tunic (garments 0 and 1) form the closed body
CLOSED = (0, 1)
# natm buckler (export_runtime.py frame): back plate on the left forearm's outer side at 60 %, on B_L_ForearmTwist
import math as _m
_fa, _ha = rig.data.bones['B_L_Forearm'].head_local, rig.data.bones['B_L_Hand'].head_local
_BY = (_ha - _fa).normalized(); _BZ = Vector((1, 0, 0)); _BZ = (_BZ - _BY * _BZ.dot(_BY)).normalized(); _BX = _BY.cross(_BZ)
_BO = _fa + (_ha - _fa) * 0.6 + _BZ * 0.045
BUCK_REST = [_BO + _BX * (0.21 * s_ * _m.cos(t_)) + _BY * (0.25 * s_ * _m.sin(t_)) + _BZ * (0.02 + 0.065 * (1 - s_ * s_))
             for s_ in (0.5, 1.0) for t_ in np.linspace(0, 2 * _m.pi, 20, endpoint=False)]
SPEAR_T = np.linspace(-0.82, 0.47, 52)   # witch staff along the left grip axis: fork end -0.82 m, crystal +0.47 m
def parity_inside(tree, p):
    """ray-parity confirmation (from xeen_ninja_claude): odd crossings of the closed skin in at least two of three
    directions; the normal test alone reported 15 cm 'depths' beside the giant's flank (left forearm, Running/Fidget/Death)"""
    odd = 0
    for d in (Vector((0.31, 0.27, 0.91)), Vector((-0.6, 0.71, -0.36)), Vector((0.83, -0.52, 0.2))):
        d.normalize(); o = p.copy(); n = 0
        for _ in range(40):
            hit = tree.ray_cast(o, d, 5.0)
            if hit[0] is None:
                break
            n += 1; o = hit[0] + d * 1e-4
        odd += n % 2
    return odd >= 2


report = {}
for an in acts:
    act = bpy.data.actions[an]; rig.animation_data_create(); rig.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range)
    worst = {}
    for f in np.arange(f0, f1 + 0.01, 0.5):
        bpy.context.scene.frame_set(int(f), subframe=float(f - int(f)))
        deps = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(deps); m = ev.to_mesh()
        P = np.array([tuple(body.matrix_world @ v.co) for v in m.vertices]); ev.to_mesh_clear()
        for s in ('L', 'R'):
            keep = ~PARTS[f'{s}_arm_all']
            # natm: the skin (garment 0) is closed - inside test; feather cards and panels are open shells - proximity
            fl = [fc for fc in faces if all(keep[i] for i in fc) and PIECE[fc[0]] in CLOSED and not SHEET[fc[0]]]
            tree = BVHTree.FromPolygons([tuple(p) for p in P], fl)
            fs = [fc for fc in faces if all(keep[i] for i in fc) and (PIECE[fc[0]] not in CLOSED or SHEET[fc[0]])]
            shell = BVHTree.FromPolygons([tuple(p) for p in P], fs)
            samples = {f'{s}_forearm': P[PARTS[f'{s}_forearm']], f'{s}_hand': P[PARTS[f'{s}_hand']]}
            hm = rig.matrix_world @ rig.pose.bones[f'B_{s}_Hand'].matrix
            if HOOKPTS:
                samples[f'{s}_hook'] = np.array([tuple(hm @ p_) for p_ in HOOKPTS[s]])
            for k, pts in samples.items():
                d, hit_piece, where = 0.0, None, None
                for j, p in enumerate(pts):
                    loc, nrm, idx, dist = tree.find_nearest(Vector(p), 0.15)
                    if loc is not None and dist > d and (Vector(p) - loc).dot(nrm) < -0.7 * dist:   # behind the face, not beside a thin edge
                        if not parity_inside(tree, Vector(p)):
                            if dist > worst.get(k + '_normal_only', (0, 0))[0]:
                                worst[k + '_normal_only'] = (dist, float(f), int(PC[fl[idx][0]]), [round(float(x), 3) for x in p])
                            continue
                        d = dist; hit_piece = int(PC[fl[idx][0]]); where = j if k.endswith('hook') else [round(float(x), 3) for x in p]
                if d > worst.get(k, (0, 0))[0]:
                    worst[k] = (d, float(f), hit_piece, where)
                # open shells: the shaft (r 1.4 cm) or a limb vertex closer than RAD to a card counts as a crossing
                rad = 0.017 if k.endswith('hook') else 0.003
                n_close = 0
                for j, p in enumerate(pts):
                    loc, nrm, idx, dist = shell.find_nearest(Vector(p), rad)
                    if loc is not None:
                        n_close += 1
                key = k + '_shell'
                if n_close > worst.get(key, (0, 0))[0]:
                    worst[key] = (n_close, float(f), int(PIECE[fs[idx][0]]) if loc is not None else None)
    report[an] = {k: ((round(v[0] * 100, 1),) if not k.endswith('_shell') else (v[0],)) + tuple(v[1:]) for k, v in worst.items()}
    print('G6', an, 'worst depth cm (frame, piece hit):', report[an])
json.dump(report, open(os.path.join(HERE, 'work', 'g6_contacts.json'), 'w'), indent=1)
