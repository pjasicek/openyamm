"""Neck seam in every clip (coordinator 2026-12-11): imports the runtime GLB, poses LOD0 through every action at 24
frames each, and measures the skin edges in the band where the face's head weights meet the neck's (2 cm below to
3 cm above the jaw plane of face_weights_ap.py, |x| < 0.14, skin only: parts from a dump_blend.py npz of the master,
matched by rest position): worst stretch and squash against rest (edge length ratio) and the worst fold (angle between
neighbouring face normals, against rest). Args: <runtime glb> <out json> <dump npz> [REWEIGHT=lo,hi] [DZ=0] (DZ: the head raised by neck_lengthen_ap.py,
the jaw plane and the lip probe move up with it, so the band holds the same face skin and the top of the longer neck)"""
import bpy, sys, json
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT, DUMP = argv[:3]
# REWEIGHT=lo,hi (metres about the jaw plane): try a face-to-head blend on the imported mesh before measuring
RW = [float(v) for v in dict(a.split('=', 1) for a in argv[3:]).get('REWEIGHT', '').split(',') if v]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name == 'Archpriest')
rig = next(m.object for m in body.modifiers if m.type == 'ARMATURE')
for o in bpy.data.objects:
    if o.type == 'MESH' and o != body: o.hide_viewport = True
_DZ = float(dict(a.split("=", 1) for a in argv[3:]).get("DZ", 0.0))
Z0, Y0, SLOPE = 0.834 + _DZ, 0.03, 0.6


def posed():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
    ev.to_mesh_clear()
    return co


rig.animation_data_create()
rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
rest = posed()
print('RESTBOX', rest.min(0).round(3).tolist(), rest.max(0).round(3).tolist())
me = body.data
# glTF import keeps z up in Blender world: front is -y
from mathutils.kdtree import KDTree
_d = np.load(DUMP); _kd = KDTree(len(_d['co']))
# the runtime GLB stands on the floor: shift into the master's space (lowest point to the dump's lowest point)
rest = rest - np.array([0.0, 0.0, rest[:, 2].min() - _d['co'][:, 2].min()])
for _i, _c in enumerate(_d['co']): _kd.insert(_c, _i)
_kd.balance()
lab = np.array([_d['lab'][_kd.find(c)[1]] if _kd.find(c)[2] < 1e-4 else -1 for c in rest])
_ni = int(np.argmin(np.linalg.norm(rest - np.array([0, 0.008, 0.889 + _DZ]), axis=1)))
_names = {g.index: g.name for g in body.vertex_groups}
print('UPPERLIP', [(_names[g.group], round(g.weight, 2)) for g in me.vertices[_ni].groups])
plane = Z0 + np.clip(rest[:, 1] - Y0, 0, None) * SLOPE
_LO = float(dict(a.split("=", 1) for a in argv[3:]).get("LO", 0.06))   # band depth below the jaw plane
band = (lab == 1) & (rest[:, 2] > plane - _LO) & (rest[:, 2] < plane + 0.08) & (np.abs(rest[:, 0]) < 0.14) & (rest[:, 2] > 0.75)
if RW:
    lo, hi = RW
    t = np.clip((rest[:, 2] - (plane + lo)) / (hi - lo), 0, 1); sw = t * t * (3 - 2 * t)
    sw[(lab != 1) | (np.abs(rest[:, 0]) > 0.14)] = 0; sw[lab == 3] = 1
    hg = body.vertex_groups['Bip01 Head']
    for i in np.nonzero(sw > 0)[0]:
        v = me.vertices[int(i)]
        old = {g.group: g.weight for g in v.groups}; tot = sum(old.values()) or 1.0
        new = {k: w / tot * (1 - sw[i]) for k, w in old.items()}; new[hg.index] = new.get(hg.index, 0) + sw[i]
        for g in list(v.groups): body.vertex_groups[g.group].remove([v.index])
        for k, w in new.items():
            if w > 1e-4: body.vertex_groups[k].add([v.index], w, 'REPLACE')
    print('REWEIGHT', lo, hi, int((sw > 0).sum()))
edges = np.array([tuple(e.vertices) for e in me.edges])
eb = edges[band[edges[:, 0]] | band[edges[:, 1]]]
L0 = np.linalg.norm(rest[eb[:, 0]] - rest[eb[:, 1]], axis=1)
keep = L0 > 1e-5; eb, L0 = eb[keep], L0[keep]
polys = [list(p.vertices) for p in me.polygons]
pb_ = [i for i, p in enumerate(polys) if band[p].any()]
# neighbouring face pairs in the band (shared edge)
emap = {}
for i in pb_:
    p = polys[i]
    for k in range(len(p)):
        e = tuple(sorted((p[k], p[(k + 1) % len(p)])))
        emap.setdefault(e, []).append(i)
pairs = np.array([v for v in emap.values() if len(v) == 2]).reshape(-1, 2)


def normals(co):
    n = []
    for p in polys:
        a, b, c = co[p[0]], co[p[1]], co[p[2]]
        x = np.cross(b - a, c - a); n.append(x / max(np.linalg.norm(x), 1e-12))
    return np.array(n)


n0 = normals(rest)
a0 = np.degrees(np.arccos(np.clip((n0[pairs[:, 0]] * n0[pairs[:, 1]]).sum(1), -1, 1)))
report = {'band_vertices': int(band.sum()), 'edges': int(len(eb)), 'clips': {}}
for act in bpy.data.actions:
    rig.animation_data.action = act
    f0, f1 = act.frame_range
    worst = {'stretch': 1.0, 'squash': 1.0, 'fold_deg': 0.0}; where = None
    for f in np.linspace(f0, f1, 24):
        bpy.context.scene.frame_set(int(round(f)))
        co = posed()
        r = np.linalg.norm(co[eb[:, 0]] - co[eb[:, 1]], axis=1) / L0
        n = normals(co)
        a = np.degrees(np.arccos(np.clip((n[pairs[:, 0]] * n[pairs[:, 1]]).sum(1), -1, 1)))
        worst['stretch'] = max(worst['stretch'], float(r.max())); worst['squash'] = min(worst['squash'], float(r.min()))
        if float((a - a0).max()) > worst['fold_deg']:
            k = int(np.argmax(a - a0)); p0 = polys[pairs[k, 0]]
            where = [round(float(v), 3) for v in rest[p0].mean(0)]
        worst['fold_deg'] = max(worst['fold_deg'], float((a - a0).max()))
    report['clips'][act.name] = {k: round(v, 3) for k, v in worst.items()}
    report['clips'][act.name]['fold_at_rest'] = where
    print('NECKSEAM', act.name, json.dumps(report['clips'][act.name]))
json.dump(report, open(OUT, 'w'), indent=1)
