"""Read the runtime file back, apply actual variant ramps, and project the skinned mesh."""
from paint_view import *
from company import Glb,Model
from bind import C as axes
sys.path.insert(0,str(P.parent/'mm7_m274_texpass_claude/scripts'))
from viewer_variants import image,bake
from functools import lru_cache
s4=work/'s4'
r4=out/'s4'
path=P/'export/mm7_m372_astra.glb'
glb=Glb(path)
doc=glb.json
ext='KHR_materials_variants'
looks=[v['name'] for v in doc['extensions'][ext]['variants']]
assert looks==['m372_'+k for k in ['aa','ab','ac','ba','bb','bc']]
def material(l,i,tier):
    pr=doc['meshes'][l]['primitives'][i]
    mappings=pr['extensions'][ext]['mappings']
    j,=[m['material'] for m in mappings if tier in m['variants']]
    return doc['materials'][j]

def embedded(l,i):
    mat=material(l,i,0)
    base=image(doc,glb.bin,mat['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB')
    mask=image(doc,glb.bin,mat['extras']['openyamm_region_mask']['index']).convert('RGBA')
    assert base.size==mask.size
    return base,mask

def colors(l,tier=0):
    return {p:bake(*embedded(l,i),material(l,i,tier)['extras']['openyamm_region_ramps']) for i,p in enumerate(parts)}

@lru_cache(None)
def geometry(l,clip='Standing',time=0,glb=glb):
    doc=glb.json
    node=doc['nodes'][-1]
    node['mesh']=l
    mesh=doc['meshes'][l]
    name=mesh['name']
    mesh['name']='M372'
    m=Model(glb)
    mesh['name']=name
    node['mesh']=0
    world=m.world(m.sample(clip,time))
    palette=world[m.joints]@m.inverse_binds
    points=[];tri=[];coords=[];ns=[];group=[]
    for i,(pr,(v,t)) in enumerate(zip(doc['meshes'][l]['primitives'],m.skinned_positions(world))):
        attrs=pr['attributes']
        j=glb.accessor(attrs['JOINTS_0']).astype(int)
        w=glb.accessor(attrs['WEIGHTS_0'])
        n=glb.accessor(attrs['NORMAL'])
        normals=unit(np.einsum('vk,vkij,vj->vi',w,palette[j,:,:][:,:,:3,:3],n))
        ns.append((normals@axes.T)[t])
        coords.append(glb.accessor(attrs['TEXCOORD_0'])[t])
        group.extend([i]*len(t))
        tri.append(t+sum(map(len,points)))
        points.append(v@axes.T*1000)
    v=np.vstack(points)
    g=np.array(group)
    return dict(pose=v,T=np.vstack(tri),normal=np.vstack(ns),uv=np.vstack(coords),group=g,tags=g,V=v)

def render(l,maps,angle=0,width=500,height=950,scale=.51,center=850,distance=3000,clip='Standing',time=0):
    view=View(width,height,scale,distance,[0,0,center],angle,**geometry(l,clip,time))
    return view.render(maps)
