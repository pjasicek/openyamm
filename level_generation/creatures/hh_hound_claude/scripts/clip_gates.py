"""Every-frame gates on a master blend (quadruped playbook floor rules; multi-head clearance).
For each clip, sampled at 30 fps: lowest skin point (floor: >= -1.5 cm), and, when extra heads exist, triangle
overlaps (BVH) of head against head (L-R, L-centre, R-centre) and of each extra head against the body (torso, legs,
tail; necks excluded, the extra necks are sunk into the shoulders by design). Head faces = faces whose dominant bone is
Head/Jaw/MawGlow (+_L/_R). Also the triangle stretch defect: no face area over 20x its rest area.
Args: -- <blend> <mesh object> <out.json>"""
import bpy, bmesh, sys, os, json
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
from head_regions import face_region

a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, a[0]))
ob = bpy.data.objects[a[1]]; rig = bpy.data.objects['Hound_Rig']
out = os.path.join(HERE, a[2])
FPS = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
me = ob.data
names = {g.index: g.name for g in ob.vertex_groups}
dom = []
for v in me.vertices:
    dom.append(names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '')
fcls = []
neck_parts = me.attributes.get('extra_neck_side')
for p in me.polygons:
    fcls.append(face_region((dom[v] for v in p.vertices), neck_parts and neck_parts.data[p.index].value))
sets = {k: [i for i, c in enumerate(fcls) if c == k] for k in ('C', 'L', 'R', 'body')}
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
        z = min(c.z for c in co)
        worst['min_z_cm'] = min(worst['min_z_cm'], z * 100)
        st = max((p.area / max(rest_area[i], 1e-12)) for i, p in enumerate(m.polygons))
        worst['stretch'] = max(worst['stretch'], st)
        if multi:
            polys = [tuple(p.vertices) for p in m.polygons]
            trees = {}
            for key, idx in sets.items():
                trees[key] = BVHTree.FromPolygons(co, [polys[i] for i in idx], all_triangles=True)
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
