"""Sample the two installed actors and position the unchanged gear for the lighting comparisons."""
from source_motion import *
src=work.parents[3]/'assets_source/worlds/mm6/models'
motion=np.load(work/'motion.npz')
def source(file,label,prop=None):
    g=Glb(file)
    obj=g.json
    m=Model(g)
    if prop:
        transform=m.world({})[0]
    else:
        world=m.world(m.sample('Standing',0))
        palette=world[m.joints]@m.inverse_binds
    for i,prim in enumerate(obj['meshes'][0]['primitives']):
        p=m.primitives[i]
        stem=label+('_head' if i else '')
        normal=g.accessor(prim['attributes']['NORMAL'])
        v=p['positions']
        if prop:
            v=(v@transform[:3,:3].T+transform[:3,3])@C.T
            normal=normal@transform[:3,:3].T@C.T
            M=prop[0]
            out=dict(v=v@M[:3,:3].T+M[:3,3],n=normal@M[:3,:3].T)
            if len(prop)>1:
                j=motion['names'].tolist().index(label)
                A=motion['StandingR'][0,j]
                out.update(posed=v@A.T+motion['StandingX'][0,j],posed_n=normal@A.T)
                assert np.max(abs(out['posed']*1000-np.load(work/'Standing_skin.npy',mmap_mode='r')[0,prop[1]:prop[1]+len(v)]))<.01
        else:
            normal=np.einsum('vk,vkij,vj->vi',p['weights'],palette[p['joints']][:,:,:3,:3],normal)
            out=dict(v=list(m.skinned_positions(world))[i][0]@C.T,n=normal@C.T)
        uv=g.accessor(prim['attributes']['TEXCOORD_0'])
        uv[:,1]=1-uv[:,1]
        tri=p['triangles']
        np.savez(work/('view_'+stem+'.npz'),**out,tri=tri,uv=uv[tri])
        mat=obj['materials'][prim['material']]
        variants=prim['extensions']['KHR_materials_variants']['mappings']
        ramps=[obj['materials'][a['material']]['extras']['openyamm_region_ramps'] for a in variants]
        (work/(stem+'.json')).write_text(json.dumps(ramps))
        for key,entry in [('region_mask',mat['extras']['openyamm_region_mask']),('normal',mat['normalTexture']),
                          ('basecolor',mat['pbrMetallicRoughness']['baseColorTexture']),
                          ('orm',mat['pbrMetallicRoughness']['metallicRoughnessTexture'])]:
            image=obj['images'][obj['textures'][entry['index']]['source']]
            view=obj['bufferViews'][image['bufferView']]
            start=view.get('byteOffset',0)
            (work/f'{stem}_{key}.png').write_bytes(g.bin[start:start+view['byteLength']])
    if not prop:
        D=np.eye(4)
        D[:3,:3]=C
        return {obj['nodes'][i]['name']:D@world[i]@D.T for i in m.joints}
old=source(work/'before_install/mm6_figc.glb','old')
guard=source(src/'mm6_gua.glb','guard')
source(src/'mm6_gua_halberd.glb','pole',[guard['Xbase']])
start=len(motion['v'])
for name in ['Shield','Axe']:
    source(work/f'mm6_figc_{name.lower()}.glb',name,[old[name],start])
    start+=len(np.load(work/'reference.npz')[name])
