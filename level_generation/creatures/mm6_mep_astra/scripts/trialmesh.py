"""Build the welded, editable mesh from the split GLB and keep the original rig."""
import bpy,numpy as np,sys,json,os
from shader import material
def replace(ob,P,series,level,save):
    w=P/'work'
    a=np.load(w/f's4/{series}/mesh{level}.npz')
    d=np.load(w/'bound.npz')
    ids,remap=np.unique(a['ids'],return_inverse=True)
    tri=a['tri']
    me=bpy.data.meshes.new('Mep')
    me.from_pydata(d['v'][ids].tolist(),[],remap[tri].tolist())
    me.update()
    assert not me.validate()
    me.uv_layers.new(name=ob.data.uv_layers.active.name).data.foreach_set('uv',a['uv'][tri].astype('f').ravel())
    for mat in ob.data.materials:me.materials.append(mat)
    me.polygons.foreach_set('material_index',a['parts'].astype('i'))
    for p in me.polygons:p.use_smooth=True
    me.normals_split_custom_set(a['normals'][tri].reshape(-1,3).tolist())
    names=[v.name for v in ob.vertex_groups]
    # Preserve authored UV boundaries on the source edges that survive.
    old=ob.data
    seams={tuple(sorted(e.vertices)) for e in old.edges if e.use_seam}
    ob.data=me
    bpy.data.meshes.remove(old)
    me.name='Mep'
    ob.vertex_groups.clear()
    groups=[ob.vertex_groups.new(name=n) for n in names]
    W=d['W'][ids]
    for i,j in zip(*np.nonzero(W)):groups[j].add([int(i)],float(W[i,j]),'REPLACE')
    if level>=2:
        path=w/f's4/{series}/lit{level}'
        ramps=json.loads((w/'s4/maps/mep_ramps.json').read_text())['materials']
        for item,stem in zip(ramps,['mep','mep_head']):
            for tier,r in item['ramps'].items():material('far_'+stem+'_'+tier[-1],r,stem,path)
    if save:
        assert level==0
        for edge in me.edges:
            edge.use_seam=tuple(sorted(ids[list(edge.vertices)])) in seams
        sys.path.insert(0,str(P.parents[2]/'tools'))
        from creature_workspace import project_guard
        bpy.context.preferences.filepaths.save_version=0
        with project_guard(P,os.environ['CREATURE_3D_TOKEN']):
            bpy.ops.wm.save_as_mainfile(filepath=str(P/'export/mm6_mep.blend'),relative_remap=True)
    return ids
