"""Executioner copy (materials Executioner_A / ExecutionerHead_A, node Executioner). Was: Archdevil textured static export (copy of the devil's export_dv.py): material Archdevil_A (body set; the
head joins it until the 1K head set exists, then ArchdevilHead_A on HeadUV when textures/ad_head_basecolor.png is there), the armature lifted so model y = 0 is the floor. Args: <blend> <out glb>"""
import bpy, sys, os
import numpy as np
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
TX = bpy.path.abspath('//../textures')
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
if rig.animation_data: rig.animation_data.action = None
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for b in rig.pose.bones: b.matrix_basis.identity()
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o is not body: bpy.data.objects.remove(o)
# Leftovers of the Meshy hands (a2): rig_ad.py cut the original arms only within 0.25 m of the wrist, so claw tips past
# that stayed as loose pieces on the finger bones and flew beside the inserted MPFB hands. Every face outside the
# inserted hands (hand == 0) whose vertices all belong mostly to finger bones goes.
import bmesh
FING = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Finger')
gname = {g.index: g.name for g in body.vertex_groups}
def dominant(v):
    gs = [(g.weight, gname[g.group]) for g in v.groups if gname[g.group].startswith('Bip01')]
    return max(gs)[1] if gs else ''
fing_v = np.array([any(k in dominant(v) for k in FING) for v in me.vertices])
hand_f = np.zeros(len(me.polygons), np.int32); me.attributes['hand'].data.foreach_get('value', hand_f)
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
drop = [f for f in bm.faces if not hand_f[f.index] and all(fing_v[v.index] for v in f.verts)]
bmesh.ops.delete(bm, geom=drop, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(me); bm.free(); me.update()
print('HANDBITS faces removed', len(drop), 'vertices', len(loose))
nf = len(me.polygons)
hd = np.zeros(nf, np.int32); pl = np.zeros(nf, np.int32)
me.attributes['head'].data.foreach_get('value', hd)
HEADSET = os.path.exists(os.path.join(TX, 'ex_head_basecolor.png'))
if not HEADSET:
    hd[:] = 0
rim = bpy.path.abspath('//ex_head_rim_faces.npy')          # neck-rim faces the head paint left black: body set (head_rim.py)
if os.path.exists(rim):
    hd[np.load(rim)] = 0
    print('RIMFACES', len(np.load(rim)))
huv, buv = me.uv_layers['HeadUV'].data, me.uv_layers['UVMap'].data
for p in me.polygons:
    if hd[p.index]:
        for li in p.loop_indices: buv[li].uv = huv[li].uv
me.uv_layers.active = me.uv_layers['UVMap']
for n in [u.name for u in me.uv_layers if u.name != 'UVMap']:
    me.uv_layers.remove(me.uv_layers[n])


def material(name, base, normal, mr):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; mat.use_backface_culling = True
    nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def tex(fname, cs):
        img = bpy.data.images.load(os.path.join(TX, fname), check_existing=True); img.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; return n
    nt.links.new(tex(base, 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
    nmap = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(normal, 'Non-Color').outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(mr, 'Non-Color').outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    return mat


me.materials.clear()
me.materials.append(material('Executioner_A', 'ex_basecolor.png', 'ex_normal_1k.png', 'ex_metal_rough_1k.png'))
if HEADSET:
    me.materials.append(material('ExecutionerHead_A', 'ex_head_basecolor.png', 'ex_head_normal_1k.png', 'ex_head_metal_rough_1k.png'))
me.polygons.foreach_set('material_index', (hd + 2 * pl).tolist())
for a in [a.name for a in me.attributes if a.name in ('head', 'hand', 'pole', 'lining', 'part', 'garm', 'srcp', 'graft_s', 'graft_side', 'fpart', 'vpart', 'whip', 'wp_s', 'wp_phi')]:
    me.attributes.remove(me.attributes[a])
for vg in [g.name for g in body.vertex_groups if g.name.startswith('MP_')]:
    body.vertex_groups.remove(body.vertex_groups[vg])
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects: o.select_set(o == body)
bpy.ops.object.shade_smooth()
lift = -min((body.matrix_world @ v.co).z for v in me.vertices)
rig.location.z += lift
bpy.context.view_layer.update()
print('LIFT', round(lift, 4))
body.name = 'Executioner'; me.name = 'Executioner'
for o in bpy.data.objects: o.select_set(o in (body, rig))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_yup=True, export_image_format='AUTO', export_attributes=False)
print('EXPORTED', OUT, len(me.polygons))
