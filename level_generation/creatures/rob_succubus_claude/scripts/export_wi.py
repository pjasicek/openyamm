"""Static skinned export of the Witch (copy of rob_archpriest_claude export_ap.py) for clips_mm9.py: Body mesh + MM9_Rig (rest, lifted onto the floor), smooth normals, glTF y-up.
Without a texture config every part gets a flat clay colour (rig and clip review); with one, materials come from it:
  {"materials": [{"name": "Archpriest_A", "parts": [1, 2, ...], "uv": "UVMap", "base": "textures/x.png",
                  "normal": "...", "orm": "..."}, ...]}
  A material with "head": true takes the faces of the `head` attribute (skin and eyes above the neck) whatever their
  part, and their UVMap corners take HeadUV (the 1K head set, after mm6_gua_rebuild_claude/scripts/export_gua.py).
Grafted hand faces (attribute `hand`) become part 7. MPFB helper groups (MP_*) are dropped.
Args: <blend> <out glb> [texture config json]"""
import bpy, sys, os, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = a[:2]; CFG = json.load(open(a[2])) if len(a) > 2 else None
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
if rig.animation_data: rig.animation_data.action = None
for x in list(bpy.data.actions): bpy.data.actions.remove(x)
for b in rig.pose.bones: b.matrix_basis.identity()
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o is not body: bpy.data.objects.remove(o)
nf = len(me.polygons)
part = np.zeros(nf, np.int32); me.attributes['part'].data.foreach_get('value', part)
if 'hand' in me.attributes:
    hd = np.zeros(nf, np.int32); me.attributes['hand'].data.foreach_get('value', hd); part[hd > 0] = 7
    me.attributes['part'].data.foreach_set('value', part.tolist())
CLAY = {0: (0.8, 0.8, 0.8), 1: (0.85, 0.82, 0.78), 2: (0.85, 0.7, 0.4), 3: (0.9, 0.9, 1.0), 4: (0.95, 0.75, 0.2),
        5: (0.9, 0.7, 0.2), 6: (0.8, 0.5, 0.35), 7: (0.6, 0.42, 0.32), 8: (0.7, 0.68, 0.64)}
me.materials.clear()
if CFG is None:
    used = sorted(set(part.tolist()))
    for k in used:
        m = bpy.data.materials.new(f'Clay_{k}'); m.use_nodes = True
        bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); bs.inputs['Base Color'].default_value = (*CLAY.get(k, (0.7, 0.7, 0.7)), 1)
        bs.inputs['Roughness'].default_value = 0.8
        me.materials.append(m)
    idx = {k: i for i, k in enumerate(used)}
    me.polygons.foreach_set('material_index', [idx[k] for k in part.tolist()])
else:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    mi = np.zeros(nf, int)
    for i, spec in enumerate(CFG['materials']):
        mat = bpy.data.materials.new(spec['name']); mat.use_nodes = True; mat.use_backface_culling = not spec.get('double_sided', False)
        nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        def tex(f, cs):
            img = bpy.data.images.load(os.path.join(base_dir, f), check_existing=True); img.colorspace_settings.name = cs
            n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; return n
        nt.links.new(tex(spec['base'], 'sRGB').outputs['Color'], bs.inputs['Base Color'])
        if spec.get('normal'):
            nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(spec['normal'], 'Non-Color').outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
        if spec.get('orm'):
            sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(spec['orm'], 'Non-Color').outputs['Color'], sp.inputs['Color'])
            nt.links.new(sp.outputs['Green'], bs.inputs['Roughness']); nt.links.new(sp.outputs['Blue'], bs.inputs['Metallic'])
        me.materials.append(mat)
        mi[np.isin(part, spec.get('parts', []))] = i
    for i, spec in enumerate(CFG['materials']):
        if spec.get('head'):
            hf = np.zeros(nf, np.int32); me.attributes['head'].data.foreach_get('value', hf)
            mi[hf > 0] = i
            huv, buv = me.uv_layers['HeadUV'].data, me.uv_layers['UVMap'].data
            for p in me.polygons:
                if hf[p.index]:
                    for l in p.loop_indices: buv[l].uv = huv[l].uv
            print('HEADMAT', spec['name'], int((hf > 0).sum()), 'faces')
    me.polygons.foreach_set('material_index', mi.tolist())
    uvname = CFG.get('uv', 'UVMap')
    me.uv_layers.active = me.uv_layers[uvname]
for n in [u.name for u in me.uv_layers if u.name != me.uv_layers.active.name]:
    me.uv_layers.remove(me.uv_layers[n])
for an in [x.name for x in me.attributes if x.name in ('hand', 'part', 'graft_s', 'graft_side', 'wside', 'head')]:
    me.attributes.remove(me.attributes[an])
for vg in [g.name for g in body.vertex_groups if g.name.startswith('MP_')]:
    body.vertex_groups.remove(body.vertex_groups[vg])
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects: o.select_set(o == body)
bpy.ops.object.shade_smooth()
# the armature lifted so model y = 0 is the floor (as export_gua.py; clips_mm9.py lift_to_floor stays false)
bpy.context.view_layer.update()
lift = -min((body.matrix_world @ v.co).z for v in me.vertices)
rig.location.z += lift
bpy.context.view_layer.update()
print('LIFT', round(lift, 4))
body.name = 'Succubus'; me.name = 'Succubus'
for o in bpy.data.objects: o.select_set(o in (body, rig))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_animations=False, export_skins=True,
                          export_yup=True, export_image_format='AUTO', export_attributes=False)
print('EXPORTED', OUT, len(me.polygons))
