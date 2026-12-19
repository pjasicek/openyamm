"""Pack the nine material previews on a copy of the frozen editable rig."""
from pathlib import Path
import bpy,sys,numpy as np,json,hashlib
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'mm6_cle_astra/scripts'))
from shader import material
work=P/'work'
tex=P/'textures'
dst=work/'stage3.blend'
bpy.ops.wm.open_mainfile(filepath=str(work/'uv.blend'))
body=bpy.data.objects['Sorcerer']
pole=bpy.data.objects['Staff']
rig=bpy.data.objects['Astra']
cfg=json.loads((tex/'sor1_ramps.json').read_text())
s=np.load(work/'staff_uv.npz')
tri=np.load(work/'pole.npz')['tri']
points=[v.co[:] for v in pole.data.vertices]
assert np.array_equal([f.vertices[:] for f in pole.data.loop_triangles],tri)
assert len(pole.vertex_groups)==1 and pole.vertex_groups[0].name=='B_Staff'
mesh=bpy.data.meshes.new('Staff UV')
mesh.from_pydata(points,[],tri.tolist())
mesh.update()
assert not mesh.validate()
mesh.polygons.foreach_set('use_smooth',np.ones(len(tri),bool))
mesh.normals_split_custom_set(s['normals'].reshape(-1,3).tolist())
mesh.attributes.new('bind_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',s['normals'].astype('f').ravel())
mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',s['uv'].astype('f').ravel())
pole.data=mesh
pole.vertex_groups.clear()
pole.vertex_groups.new(name='B_Staff').add(list(range(len(points))),1.,'REPLACE')
for i,entry in enumerate(cfg['materials']):
    name=entry['name']
    for version in cfg['variants']:
        mat=material(version+'_'+name,entry['ramps'][version],'sor1_'+name,tex)
        if version=='sor1_c':
            if name=='staff':mesh.materials.append(mat)
            else:body.data.materials[i]=mat
rig.animation_data.action=bpy.data.actions['Standing']
sc=bpy.context.scene
sc.frame_set(0)
sc.frame_end=90
sc['sor1_variants']=json.dumps(cfg)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='TEXTURE'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dst))
pole=bpy.data.objects['Staff']
body=bpy.data.objects['Sorcerer']
assert np.array_equal(points,[v.co[:] for v in pole.data.vertices])
assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in pole.data.vertices)
d=np.load(work/'s2/rig.npz')
assert np.array_equal(d['tri'],[p.vertices[:] for p in body.data.polygons])
assert np.array_equal(tri,[f.vertices[:] for f in pole.data.polygons])
for name,obj in [('body',body),('head',body),('staff',pole)]:
    a=np.load(work/(name+'_uv.npz'))
    uv=np.array([p.uv[:] for p in obj.data.uv_layers.active.data]).reshape(-1,3,2)
    if name!='staff':uv=uv[a['which']]
    assert np.array_equal(uv,a['uv'].astype('f'))
    for t in cfg['variants']:
        nodes=bpy.data.materials[t+'_'+name].node_tree.nodes
        imgs=[q.image for q in nodes if q.type=='TEX_IMAGE']
        assert len(imgs)==4
        for img in imgs:
            assert img.packed_file and img.packed_file.data==(tex/Path(img.filepath).name).read_bytes()
assert all(k in bpy.data.actions for k in json.loads((work/'s2/clips.json').read_text()))
print('Verified UVs, staff weights, actions, 9 materials and 12 packed images')
