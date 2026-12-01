"""UV-preserving reduction ladder for a rigged creature (pilot: MM6 Fire Lizard `drag`).

Quadric collapse (Blender Decimate) on the existing mesh keeps its UVs, textures and skin weights, so nothing is
re-textured. Head/Jaw are protected through a weight group, the collapse is X-symmetric, influences are limited to 4.
For each ratio: triangles, open edges, two-way surface error against the source over every 3rd frame of every
clip (candidate -> source catches bulges, source -> candidate catches lost spikes/claws), and 6 silhouette +
6 textured renders for compare_ladder.py. Writes work/ladder.json, work/ladder.blend, review/ladder/*.png."""
import json
import math
import os
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATIOS = [float(r) for r in os.environ.get('REA_RATIOS', '0.70,0.55,0.45,0.35').split(',')]
MESH, RIG = os.environ.get('REA_MESH', 'Body'), os.environ.get('REA_RIG', 'Rig')
PROTECT = os.environ.get('REA_PROTECT', 'Head,Jaw').split(',')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'source.blend'))
scene = bpy.context.scene
src = bpy.data.objects[MESH]; rig = bpy.data.objects[RIG]
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not src:
        o.hide_render = True


def select_only(obj):
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj


def rest():
    rig.animation_data.action = None
    for b in rig.pose.bones:
        b.matrix_basis.identity()
    bpy.context.view_layer.update()


rest()
# protection weights: summed weight of the protected bones
prot = src.vertex_groups.new(name='ReduceProtect')
idx = {g.index for g in src.vertex_groups if any(p and p in g.name for p in PROTECT)}
for v in src.data.vertices:
    w = min(1.0, sum(g.weight for g in v.groups if g.group in idx))
    if w > 0:
        prot.add([v.index], w, 'REPLACE')

# UV seams are locked too (user review: the belly plates slid apart where collapses crossed the belly's UV split):
# a vertex whose face corners carry different UVs lies on a seam and keeps full protection.
bm_ = bmesh.new(); bm_.from_mesh(src.data); uvl_ = bm_.loops.layers.uv.active
seam = [v.index for v in bm_.verts if len({tuple(round(c, 5) for c in l[uvl_].uv) for l in v.link_loops}) > 1
        or v.is_boundary]
bm_.free()
prot.add(seam, 1.0, 'REPLACE')
print('SEAM vertices locked', len(seam), 'of', len(src.data.vertices))

METHOD = os.environ.get('REA_METHOD', 'blender')


def pieces(mesh):
    """connected piece id per vertex"""
    import numpy as np
    parent = list(range(len(mesh.vertices)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for e in mesh.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b:
            parent[a] = b
    return np.array([find(i) for i in range(len(mesh.vertices))])


def piece_weights(c):
    """djn (knight: overlapping fauld/tasset/cuirass plates): weights by nearest vertex of the matching source piece. The nearest-face transfer mixed a wrist
    bracelet's weights with the hand skin under it (a 43 mm stretched spike in Death); a separate piece (bracelet,
    armband, teeth) must only take weights from its own source piece."""
    import numpy as np
    from mathutils import kdtree
    sco = np.array([v.co[:] for v in src.data.vertices]); spc = pieces(src.data)
    gname = {g.index: g.name for g in src.vertex_groups}
    sw = [[(gname[g.group], g.weight) for g in v.groups if gname[g.group] != 'ReduceProtect'] for v in src.data.vertices]
    full = kdtree.KDTree(len(sco))
    for i, co in enumerate(sco):
        full.insert(co, i)
    full.balance()
    cco = np.array([v.co[:] for v in c.data.vertices]); cpc = pieces(c.data)
    trees = {}
    for pc in np.unique(cpc):
        ids = np.flatnonzero(cpc == pc)
        votes = np.bincount([spc[full.find(cco[i])[1]] for i in ids])
        sp = int(votes.argmax())
        if sp not in trees:
            sids = np.flatnonzero(spc == sp); t = kdtree.KDTree(len(sids))
            for j in sids:
                t.insert(sco[j], int(j))
            t.balance(); trees[sp] = t
        for i in ids:
            j = trees[sp].find(cco[i])[1]
            v = c.data.vertices[int(i)]
            for g in list(v.groups):
                c.vertex_groups[g.group].remove([int(i)])
            for name, w in sw[j]:
                c.vertex_groups[name].add([int(i)], w, 'REPLACE')


def exact_weights(c, sidx):
    """Vertices that are source vertices keep the source weights exactly (MM8 Dragon: nearest transfer gave lower-lip
    vertices the coincident upper lip's Head weights, and the open jaw stretched a box between them)."""
    gname = {g.index: g.name for g in src.vertex_groups}
    for i, j in enumerate(sidx.tolist()):
        if j < 0:
            continue
        v = c.data.vertices[i]
        for g in list(v.groups):
            c.vertex_groups[g.group].remove([i])
        for g in src.data.vertices[j].groups:
            if gname[g.group] != 'ReduceProtect':
                c.vertex_groups[gname[g.group]].add([i], g.weight, 'REPLACE')


def component_weights(c, r):
    """REA_WEIGHTS=component: weights from work/weights_r<NN>.npz (uv_weights.py) replace the nearest-face transfer."""
    import numpy as np
    w = np.load(os.path.join(HERE, 'work', f'weights_r{int(round(r * 100))}.npz'))
    names, out = [str(n) for n in w['names']], w['weights']
    for k, name in enumerate(names):
        g = c.vertex_groups.get(name)
        if g is None:
            continue
        g.remove(list(range(len(c.data.vertices))))
        for i in np.where(out[:, k] > 1e-4)[0]:
            g.add([int(i)], float(out[i, k]), 'REPLACE')


def transfer_normals(c):
    """REA_NORMALS=transfer (MM8 Necromancer): the source's glTF normals are custom sculpt normals (face wrinkles,
    hair strands); smooth normals of the candidate flattened them. Copy the custom normals from the nearest source
    face (interpolated), in the rest pose.
    WARNING (MM8 Dragon check): source.blend is welded by import_source.py, and Blender stores custom normals relative
    to the default normals, so the weld scrambles them; transferring from it painted fake wrinkles that the installed
    GLB does not have. Judge normals only from GLBs imported directly (glb_close.py) and transfer, if ever, from an
    unwelded import of the source GLB."""
    tmp = src.copy(); tmp.data = src.data.copy(); scene.collection.objects.link(tmp)
    for m in list(tmp.modifiers):
        tmp.modifiers.remove(m)
    dt = c.modifiers.new('N', 'DATA_TRANSFER'); dt.object = tmp; dt.use_loop_data = True
    dt.data_types_loops = {'CUSTOM_NORMAL'}; dt.loop_mapping = 'POLYINTERP_NEAREST'; dt.use_object_transform = False
    select_only(c); bpy.ops.object.modifier_apply(modifier=dt.name)
    bpy.data.objects.remove(tmp, do_unlink=True)


def reline(c, d):
    """REA_RELINE=<lined .npy per mesh_in face> (Highwayman, prio-1 relaxed set): the linings were dropped from the cut
    (REA_DROP_FACES); rebuild them from the reduced outer shell the way finish_hw.py made them: the candidate faces whose
    nearest kept source face (rest centroid) had a lining twin are copied 3 mm inward along the area-weighted normal of
    the selected faces, reversed, same weights, every corner on the material's dark lining texel (the source linings' UV)."""
    import numpy as np
    from mathutils import kdtree
    src_np = np.load(os.path.join(HERE, 'work', 'mesh_in.npz'))
    lined = np.load(os.environ['REA_RELINE']); drop = np.load(os.environ['REA_DROP_FACES'])
    SV, SF = src_np['verts'], src_np['faces']; sw = src_np['wuv'].reshape(-1, 3, 2)
    dark = {}
    for f in np.where(drop)[0]:
        dark.setdefault(int(sw[f, 0, 0] // 2), sw[f, 0] - [2.0 * int(sw[f, 0, 0] // 2), 0])
    ok = np.where(~drop)[0]; sc = SV[SF[ok]].mean(1); tree = kdtree.KDTree(len(ok))
    for i, q in enumerate(sc):
        tree.insert(q, i)
    tree.balance()
    bm = bmesh.new(); bm.from_mesh(c.data)
    tagl = bm.faces.layers.int.get('reline') or bm.faces.layers.int.new('reline')   # before any face reference
    bm.faces.ensure_lookup_table()
    cen = np.array([f.calc_center_median()[:] for f in bm.faces])
    nn = [tree.find(q)[1] for q in cen]; sel = [f for f, k in zip(bm.faces, nn) if lined[ok[k]]]
    if 'group' in d.files:                      # the skirt group is lined whole
        sel = sorted(set(sel) | {f for f in bm.faces if d['group'][f.index] == int(os.environ.get('REA_RELINE_GROUP', '3'))}, key=lambda f: f.index)
    vn = {}
    for f in sel:
        for v in f.verts:
            vn.setdefault(v, Vector()); vn[v] += f.normal * f.calc_area()
    dup = bmesh.ops.duplicate(bm, geom=sel); vmap = dup['vert_map']
    newf = [x for x in dup['geom'] if isinstance(x, bmesh.types.BMFace)]
    for v, n_ in vn.items():
        if n_.length > 1e-12:
            vmap[v].co = v.co - n_.normalized() * float(os.environ.get('REA_RELINE_OFFSET', '0.003'))
    bmesh.ops.reverse_faces(bm, faces=newf)
    for f in newf:
        f[tagl] = 1
    uvl = bm.loops.layers.uv.active
    for f in newf:
        for l in f.loops:
            l[uvl].uv = tuple(dark[f.material_index])
    bm.to_mesh(c.data); bm.free(); c.data.update()
    print('RELINE', c.name, 'outer faces', len(sel), 'lining faces', len(newf), flush=True)


def from_npz(r):
    """Texture-aware MeshLab result -> skinned candidate: wedge UVs, material by the u offset, weights by data
    transfer from the source (nearest face interpolated), 4 influences (REA_INFLUENCES)."""
    import numpy as np
    d = np.load(os.path.join(HERE, 'work', f'mesh_r{int(round(r * 100))}.npz'))
    me = bpy.data.meshes.new(f'Cand_{int(round(r * 100))}')
    me.from_pydata([tuple(v) for v in d['verts'].tolist()], [], [tuple(f) for f in d['faces'].tolist()])
    me.update()
    for m in src.data.materials:
        me.materials.append(m)
    uvl = me.uv_layers.new(name=src.data.uv_layers.active.name)
    w = d['wuv']
    for p in me.polygons:
        mat = int(w[p.index * 3][0] // 2)
        p.material_index = min(mat, len(me.materials) - 1); p.use_smooth = True
        for k, li in enumerate(p.loop_indices):
            u, v = w[p.index * 3 + k]
            uvl.data[li].uv = (u - 2.0 * mat, v)
    c = bpy.data.objects.new(f'Cand_{int(round(r * 100))}', me); scene.collection.objects.link(c); c.hide_render = True
    # parent first, then the source's local transform: setting matrix_world before the parent added a rig with its
    # own transform twice (MM8 Nightmare and Naga: every candidate 4 cm off the source)
    c.parent = src.parent
    if c.parent is not None:
        c.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    c.matrix_basis = src.matrix_basis.copy()
    for g in src.vertex_groups:
        if g.name != 'ReduceProtect':
            c.vertex_groups.new(name=g.name)
    tmp = src.copy(); tmp.data = src.data.copy(); scene.collection.objects.link(tmp)
    for m in list(tmp.modifiers):
        tmp.modifiers.remove(m)
    dt = c.modifiers.new('W', 'DATA_TRANSFER'); dt.object = tmp; dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'; dt.use_object_transform = False
    select_only(c); bpy.ops.object.modifier_apply(modifier=dt.name)
    bpy.data.objects.remove(tmp, do_unlink=True)
    if os.environ.get('REA_WEIGHTS') == 'component':
        component_weights(c, r)
    elif os.environ.get('REA_PIECE_WEIGHTS', '1') == '1':
        piece_weights(c)
    if 'src_index' in d.files:
        exact_weights(c, d['src_index'])
    bpy.ops.object.vertex_group_limit_total(limit=int(os.environ.get('REA_INFLUENCES', '4')))
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    if os.environ.get('REA_NORMALS') == 'transfer':
        transfer_normals(c)
    if os.environ.get('REA_RELINE'):
        reline(c, d)
    a = c.modifiers.new('Armature', 'ARMATURE'); a.object = rig
    return c


cands = {}
for r in RATIOS:
    if METHOD == 'texture':
        cands[r] = from_npz(r)
        continue
    c = src.copy(); c.data = src.data.copy(); c.name = f'Cand_{int(round(r * 100))}'
    scene.collection.objects.link(c); c.hide_render = True
    select_only(c)
    for m in list(c.modifiers):
        if m.type == 'ARMATURE':
            c.modifiers.remove(m)
    d = c.modifiers.new('Reduce', 'DECIMATE'); d.decimate_type = 'COLLAPSE'; d.ratio = r
    d.use_collapse_triangulate = True; d.use_symmetry = True; d.symmetry_axis = 'X'
    # the group selects what decimates: inverted, the head/jaw weights protect
    d.vertex_group = 'ReduceProtect'; d.invert_vertex_group = True; d.vertex_group_factor = 4.0
    bpy.ops.object.modifier_apply(modifier=d.name)
    bpy.ops.object.vertex_group_limit_total(limit=int(os.environ.get('REA_INFLUENCES', '4')))
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    a = c.modifiers.new('Armature', 'ARMATURE'); a.object = rig
    cands[r] = c


def stats(obj):
    """triangles; open edges without the relined patches (their outlines follow the reduced faces; REA_SRC_OPEN gives
    the source's open edges without its linings)"""
    b = bmesh.new(); b.from_mesh(obj.data)
    tl = b.faces.layers.int.get('reline')
    if tl is not None:
        bmesh.ops.delete(b, geom=[f for f in b.faces if f[tl] == 1], context='FACES')
    tris = sum(len(f.vertices) - 2 for f in obj.data.polygons)
    out = (tris, sum(1 for e in b.edges if e.is_boundary))
    b.free(); return out


def evaluated(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    b = bmesh.new(); b.from_object(obj, dg); b.transform(obj.matrix_world)
    return b


def error(a_obj, b_obj):
    """max over both directions of vertex -> nearest surface distances (metres)"""
    ba, bb = evaluated(a_obj), evaluated(b_obj)
    ta, tb = BVHTree.FromBMesh(ba), BVHTree.FromBMesh(bb)
    d1 = [tb.find_nearest(v.co)[3] for v in ba.verts]
    d2 = [ta.find_nearest(v.co)[3] for v in bb.verts]
    ba.free(); bb.free()
    return [x for x in d1 + d2 if x is not None]


result = {'source': dict(zip(('tris', 'open_edges'), stats(src))), 'candidates': {}}
if os.environ.get('REA_SRC_OPEN'):
    result['source']['open_edges'] = int(os.environ['REA_SRC_OPEN'])
for r, c in cands.items():
    allerr = []; worst = (0, '')
    for act in bpy.data.actions:
        rig.animation_data.action = act
        if getattr(act, 'slots', None) is not None and len(act.slots):
            rig.animation_data.action_slot = act.slots[0]
        f0, f1 = (int(x) for x in act.frame_range)
        for f in range(f0, f1 + 1, 3):
            scene.frame_set(f)
            e = error(c, src); allerr += e
            if max(e) > worst[0]:
                worst = (max(e), f'{act.name}:{f}')
    allerr.sort()
    tris, opened = stats(c)
    result['candidates'][str(r)] = {'tris': tris, 'open_edges': opened,
                                    'p99_mm': round(allerr[int(len(allerr) * .99)] * 1000, 2),
                                    'max_mm': round(worst[0] * 1000, 2), 'worst_at': worst[1]}
    print('LADDER', r, result['candidates'][str(r)], flush=True)

# renders: 6 silhouettes (workbench flat) + 6 textured (Eevee) per mesh, rest pose... and Standing frame 0
rest()
rig.animation_data.action = bpy.data.actions.get('Standing'); scene.frame_set(0)
if len(bpy.data.actions['Standing'].slots):
    rig.animation_data.action_slot = bpy.data.actions['Standing'].slots[0]
scene.frame_set(0)
lo = Vector([min((src.matrix_world @ Vector(b))[k] for b in src.bound_box) for k in range(3)])
hi = Vector([max((src.matrix_world @ Vector(b))[k] for b in src.bound_box) for k in range(3)])
ctr = (lo + hi) / 2; size = (hi - lo).length
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); scene.collection.objects.link(cam); scene.camera = cam
cam.data.lens = 50
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
sun.rotation_euler = (math.radians(45), 0, math.radians(-35)); scene.collection.objects.link(sun)
world = bpy.data.worlds.new('W'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.33, .34, .37, 1)
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x, scene.render.resolution_y = 512, 512
VIEWS = {'front': (0, -1, .25), 'back': (0, 1, .3), 'left': (1, 0, .2), 'right': (-1, 0, .2), 'q34': (.75, -.75, .35),
         'top': (.1, -.2, 1)}
out = os.path.join(HERE, 'review', 'ladder'); os.makedirs(out, exist_ok=True)
meshes = {'source': src, **{f'r{int(round(r * 100))}': c for r, c in cands.items()}}
for label, obj in meshes.items():
    for o in meshes.values():
        o.hide_render = o is not obj
    for vname, d in VIEWS.items():
        dv = Vector(d).normalized()
        cam.location = ctr + dv * size * 1.6
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        for mode in ('sil', 'tex'):
            if mode == 'sil':
                scene.render.engine = 'BLENDER_WORKBENCH'; scene.display.shading.light = 'FLAT'
                scene.display.shading.color_type = 'SINGLE'; scene.display.shading.single_color = (1, 1, 1)
                scene.render.film_transparent = True
            else:
                scene.render.engine = 'BLENDER_EEVEE'; scene.render.film_transparent = False
            scene.render.filepath = os.path.join(out, f'{label}_{vname}_{mode}.png')
            bpy.ops.render.render(write_still=True)
json.dump(result, open(os.path.join(HERE, 'work', 'ladder.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'ladder.blend'))
print('DONE')
