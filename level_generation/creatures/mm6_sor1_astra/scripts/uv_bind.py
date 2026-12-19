"""Install the UVs on an editable copy and verify the frozen bind and skinned samples."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from freeze import *
out=P/'review/s3'
dst=work/'uv.blend'
names=source['names'].tolist()
J,weight=source['joints'],source['weights']
v=source['v']
B=names.index('B_Staff')
wood=source['wood']+source['bind'][B,:3,3]
uv=np.full((len(T),3,2),np.nan,dtype='f')
sets=np.full(len(T),-1,dtype='i')
regions,indices=np.unique(source['tags'],return_inverse=True)
for k,name in enumerate(('body','head')):
    report=json.loads((out/(name+'_overlap.json')).read_text())
    assert report['min_signed_area']>0 and not report['overlaps']
    part=np.load(work/(name+'_uv.npz'))
    sel=part['which']
    assert np.all(sets[sel]<0)
    uv[sel]=part['uv']
    sets[sel]=k
assert np.isfinite(uv).all() and (sets>=0).all()
assert np.array_equal(sets==1,np.isin(source['tags'],'Face Hair Neck Brow Beard Ear Lash Eye Iris Pupil Limbus Lip'.split()))
def weights(ob):
    return [sorted((p.group,p.weight) for p in a.groups) for a in ob.data.vertices]
coords=[a.co[:] for a in me.vertices]
ws=weights(body)
assert names==[g.name for g in body.vertex_groups]
# Compare the two end UVs on either side of every edge, including the strip boundaries.
edges={}
seams=set()
for k,f in enumerate(T):
    for i,b in enumerate(f):
        a=f[i-1]
        key=tuple(sorted((int(a),int(b))))
        u=uv[k,[i-1,i] if a<b else [i,i-1]].ravel()
        side=(sets[k],*u)
        if key in edges and edges[key]!=side:seams.add(key)
        edges[key]=side
forced=json.loads((out/'body_pack.json').read_text())['forced_borders']
missing=[edge for edge in forced if tuple(sorted(edge)) not in seams]
print('Forced cuts',len(forced),'missing',len(missing),missing[:8])
assert not missing
if not dst.exists():
    n=bpy.data.meshes.new('Sorcerer UV')
    n.from_pydata(coords,[],T.tolist())
    n.update()
    assert not n.validate()
    n.polygons.foreach_set('use_smooth',np.ones(len(T),dtype=bool))
    sharp={e.key for e in me.edges if e.use_edge_sharp}
    for edge in n.edges:edge.use_edge_sharp=edge.key in sharp
    n.normals_split_custom_set(normals.reshape(-1,3).tolist())
    # Blender encodes normals close to the smooth vertex normal as automatic.
    # Preserve the exact float bind normals used for both paint meshes too.
    n.attributes.new('bind_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normals.astype('f').ravel())
    n.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())
    for edge in n.edges:edge.use_seam=edge.key in seams
    n.attributes.new('region','INT','FACE').data.foreach_set('value',indices.astype('i'))
    body['regions']=json.dumps(regions.tolist())
    for name in ('Body','Head'):
        mat=bpy.data.materials.new(name+' checker')
        mat.use_nodes=True
        nt=mat.node_tree
        surf=nt.nodes.get('Principled BSDF')
        surf.inputs['Roughness'].default_value=.85
        coord=nt.nodes.new('ShaderNodeTexCoord')
        coord.location=(-820,300)
        check=nt.nodes.new('ShaderNodeTexChecker')
        check.location=(-500,300)
        check.inputs['Scale'].default_value=64 if name=='Body' else 32
        check.inputs['Color1'].default_value=(.05,.15,.23,1) if name=='Body' else (.27,.085,.043,1)
        check.inputs['Color2'].default_value=(.70,.81,.82,1) if name=='Body' else (.94,.73,.47,1)
        nt.links.new(coord.outputs['UV'],check.inputs['Vector'])
        nt.links.new(check.outputs['Color'],surf.inputs['Base Color'])
        n.materials.append(mat)
    n.polygons.foreach_set('material_index',sets)
    body.data=n
    body.vertex_groups.clear()
    for name in names:body.vertex_groups.new(name=name)
    for i,row in enumerate(ws):
        for j,val in row:body.vertex_groups[j].add([i],val,'REPLACE')
    assert weights(body)==ws
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dst))
sc=bpy.context.scene
body=bpy.data.objects['Sorcerer']
n=body.data
assert [p.co[:] for p in n.vertices]==coords and weights(body)==ws
assert names==[g.name for g in body.vertex_groups]
assert np.array_equal([p.vertices[:] for p in n.polygons],T)
assert np.array_equal([p.material_index for p in n.polygons],sets)
assert np.array_equal([p.value for p in n.attributes['region'].data],indices)
assert np.array_equal([p.uv[:] for p in n.uv_layers.active.data],uv.reshape(-1,2))
assert {e.key for e in n.edges if e.use_seam}==seams
errN=float(abs(np.array([c.vector[:] for c in n.corner_normals])-normals.reshape(-1,3)).max())
print('Normal difference',errN,flush=True)
assert np.array_equal([a.vector[:] for a in n.attributes['bind_normal'].data],normals.reshape(-1,3))
difference=np.linalg.norm(np.array([c.vector[:] for c in n.corner_normals])-normals.reshape(-1,3),axis=1)
angle=float(np.degrees(2*np.arcsin(difference.max()*.5)))
assert angle<.4 and np.quantile(difference,.99)<.001
rig=bpy.data.objects['Astra']
errors={}
for role in json.loads((W/'clips.json').read_text()):
    rig.animation_data.action=bpy.data.actions[role]
    g=np.load(W/(role+'_bake.npy'))
    for k in range(len(g)):
        sc.frame_set(k//2,subframe=(k%2)/2)
        deps=bpy.context.evaluated_depsgraph_get()
        M=np.einsum('nk,nkij->nij',weight,g[k,J,:3])
        target=np.einsum('nij,nj->ni',M,np.c_[v,np.ones(len(v))])
        for obj,t in [(body,target),(bpy.data.objects['Staff'],wood@g[k,B,:3,:3].T+g[k,B,:3,3])]:
            a=np.empty(3*len(t),np.float32)
            obj.evaluated_get(deps).data.vertices.foreach_get('co',a)
            err=float(np.abs(a.reshape(-1,3)*1000-t).max())
            errors[role]=max(errors.get(role,0),err)
            assert err<.1,(role,k,obj.name,err)
    print(role,errors[role],flush=True)
assert digest(master)==lock[master.name]
(out/'uv_reopened.json').write_text(json.dumps(dict(max_display_angle_deg=angle,max_normal_delta=errN,forced=len(forced),
    seams=len(seams),max_error_mm=errors),indent=2))

for k,name in enumerate(('body','head')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(work/(name+'.glb')))
    obj,=[a for a in bpy.context.scene.objects if a.type=='MESH']
    m=obj.data
    assert len(m.polygons)==np.sum(sets==k) and len(m.materials)==1
    assert np.allclose([p.uv[:] for p in m.uv_layers.active.data],uv[sets==k].reshape(-1,2),atol=2e-7)
    tex,=[a.image for a in m.materials[0].node_tree.nodes if a.type=='TEX_IMAGE']
    expected=1024 if k else 2048
    assert tuple(tex.size)==(expected,expected)
    print(name,len(m.polygons),tex.size[:],'reimported')
