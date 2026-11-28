"""The hound project's clip gates (hh_hound_claude/scripts/clip_gates.py, same rules and region split) on a GLB
instead of its master blend, so the installed export and the reduction are measured the same way.
Every clip at 30 fps: lowest skin point (>= -1.5 cm), the largest face area over its rest area (<= 20), and BVH
triangle overlaps of head against head (L-R, L-C, R-C) and of each extra head against the body (necks excluded:
the side necks are sunk into the shoulders by design). Head faces = dominant bone Head/Jaw/MawGlow (+_L/_R); the
master's `extra_neck_side` attribute is rebuilt from the mesh: body-dominated faces of a connected piece (welded by
position) that holds side-head faces are side neck.
Args: -- <glb> <mesh node> <out.json>"""
import bpy, sys, os, json, collections
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'hh_hound_claude', 'scripts'))
from head_regions import face_region, bone_region

a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, a[0]))
ob = bpy.data.objects[a[1]]; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
out = os.path.join(HERE, a[2])
FPS = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
me = ob.data
names = {g.index: g.name for g in ob.vertex_groups}
dom = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in me.vertices]
# connected pieces welded by position
key = [tuple(round(c, 5) for c in v.co) for v in me.vertices]
first = {}
parent = list(range(len(me.vertices)))
def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]; i = parent[i]
    return i
for i, k in enumerate(key):
    j = first.setdefault(k, i)
    if j != i:
        parent[find(i)] = find(j)
for p in me.polygons:
    vs = list(p.vertices)
    for v in vs[1:]:
        parent[find(v)] = find(vs[0])
fpiece = [find(p.vertices[0]) for p in me.polygons]
raw = [face_region((dom[v] for v in p.vertices), False) for p in me.polygons]
side_pieces = {pc for pc, r in zip(fpiece, raw) if r in ('L', 'R')}
fcls = [face_region((dom[v] for v in p.vertices), pc in side_pieces) for p, pc in zip(me.polygons, fpiece)]
sets = {k: [i for i, c in enumerate(fcls) if c == k] for k in ('C', 'L', 'R', 'body')}
print('REGIONS', {k: len(v) for k, v in sets.items()}, 'neck', fcls.count('neck'))
multi = bool(sets['L'])
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
em = ob.evaluated_get(dg).to_mesh()
rest_area = [p.area for p in em.polygons]
ob.evaluated_get(dg).to_mesh_clear()
rig.data.pose_position = 'POSE'
pairs = [('L', 'R'), ('L', 'C'), ('R', 'C'), ('L', 'body'), ('R', 'body')] if multi else []
report = {}
for act in bpy.data.actions:
    rig.animation_data.action = act
    if len(getattr(act, 'slots', [])):
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = max(1, int(round((f1 - f0) / FPS * 30)))
    worst = {'min_z_cm': 1e9, 'stretch': 0.0}
    ov = {f'{x}-{y}': 0 for x, y in pairs}; ov_frames = {f'{x}-{y}': [] for x, y in pairs}
    for k in range(n + 1):
        fr = f0 + (f1 - f0) * k / n
        bpy.context.scene.frame_set(int(fr), subframe=fr - int(fr))
        dg = bpy.context.evaluated_depsgraph_get()
        e = ob.evaluated_get(dg); m = e.to_mesh()
        W = e.matrix_world
        co = [W @ v.co for v in m.vertices]
        worst['min_z_cm'] = min(worst['min_z_cm'], min(c.z for c in co) * 100)
        worst['stretch'] = max(worst['stretch'], max((p.area / max(rest_area[i], 1e-12)) for i, p in enumerate(m.polygons)))
        if multi:
            polys = [tuple(p.vertices) for p in m.polygons]
            trees = {kk: BVHTree.FromPolygons(co, [polys[i] for i in idx], all_triangles=True) for kk, idx in sets.items()}
            for x, y in pairs:
                c = len(trees[x].overlap(trees[y]))
                if c:
                    ov[f'{x}-{y}'] += c; ov_frames[f'{x}-{y}'].append(round((fr - f0) / FPS, 3))
        e.to_mesh_clear()
    report[act.name] = {'frames': n + 1, 'min_z_cm': round(worst['min_z_cm'], 2),
                        'max_area_ratio': round(worst['stretch'], 2),
                        'overlap_pairs': ov, 'overlap_times': {k: v[:8] for k, v in ov_frames.items() if v},
                        'pass': worst['min_z_cm'] >= -1.5 and worst['stretch'] <= 20 and not any(ov.values())}
    print('GATE', act.name, json.dumps(report[act.name]))
json.dump(report, open(out, 'w'), indent=1)
print('GATES_ALL_PASS', all(r['pass'] for r in report.values()))
