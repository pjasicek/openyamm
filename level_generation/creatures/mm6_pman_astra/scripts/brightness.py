"""Estimate the game exposure on matte cloth from the lead's three crops and both runtime meshes."""
import io,json,sys
import numpy as np
from PIL import Image
from inputs import Glb,Model,P
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA

def chest(xyz,uv,height):
    # Orthographic front approximation of the 40 x 52 box, 485 px actor height.
    v=xyz*485/height
    y,x=np.mgrid[0:52,0:40]
    grid=np.stack([x-19.5,485-109-y-.5],-1)
    xy=v[:,:,:2]
    selected=(xy.min(1)<=grid.max((0,1))).all(1)&(xy.max(1)>=grid.min((0,1))).all(1)
    depth=np.full(x.shape,-np.inf)
    result=np.zeros((*x.shape,2))
    for t,u in zip(v[selected],uv[selected]):
        ab=(grid-t[0,:2])@np.linalg.inv(t[1:,:2]-t[0,:2])
        z=t[0,2]+ab@(t[1:,2]-t[0,2])
        take=(ab>=0).all(-1)&(ab.sum(-1)<=1)&(z>depth)
        result[take]=u[0]+ab[take]@(u[1:]-u[0])
        depth[take]=z[take]
    assert np.isfinite(depth).all()
    return result

def sample(image,uv):
    im=np.asarray(image.convert('RGB'))
    x,y=(uv*image.size).astype(int).transpose(2,0,1)
    return im[y,x]/255.

def albedo(path, level=0):
    g=Glb(path)
    doc=g.json
    node,=[n for n in doc['nodes'] if 'mesh' in n]
    mesh=doc['meshes'][node['mesh']]
    if level:
        # Pose the requested LOD as the visible mesh in memory for the house LOD0 sampler.
        node['mesh']=mesh['extras']['openyamm_lods'][level-1]
        mesh=doc['meshes'][node['mesh']]
        mesh['name']='Peasant'
    model=Model(g)
    def image(ref):
        item=doc['images'][doc['textures'][ref['index']]['source']]
        view=doc['bufferViews'][item['bufferView']]
        k=view.get('byteOffset',0)
        return Image.open(io.BytesIO(g.bin[k:k+view['byteLength']]))
    posed=model.skinned_positions(model.world(model.sample('Standing',0)))
    v,f=posed[0]
    prim=mesh['primitives'][0]
    uv=chest(v[f],g.accessor(prim['attributes']['TEXCOORD_0'])[f],max(x[:,1].max() for x,_ in posed))
    ext='KHR_materials_variants'
    tiers=doc['extensions'][ext]['variants']
    result={}
    for m in prim['extensions'][ext]['mappings']:
        tier,=m['variants']
        name=tiers[tier]['name']
        mat=doc['materials'][m['material']]
        base=sample(image(mat['pbrMetallicRoughness']['baseColorTexture']),uv)
        ex=mat['extras']
        mask=sample(image(ex['openyamm_region_mask']),uv)
        assert mask[...,0].mean()>.995
        rgb=255*apply(base,mask,ex['openyamm_region_ramps'])
        result[name]=float((rgb@LUMA).mean())
    assert sorted(result)==['pman_a','pman_b','pman_c']
    return result

# Compare the same projected chest on both exports. Only the lead's in-game values set exposure.
measured=dict(A=67.2,B=58.8,C=49.0)
limits=dict(A=(67.2*.97,67.2*1.03),B=(63,66),C=(53,56))
old=albedo(P/'work/before_s4b/mm6_pman_astra.glb')
new=[albedo(P/'export'/(P.name+'.glb'),i) for i in range(4)]
report={}
for k in 'ABC':
    tier='pman_'+k.lower()
    prior=old[tier]
    dyed=np.array([row[tier] for row in new])
    predicted=dyed*measured[k]/prior
    report[k]=dict(game_before=measured[k],limits=limits[k],old_albedo=prior,albedo_by_lod=dyed.tolist(),
                   estimated_by_lod=predicted.tolist(),difference_pct=(100*(dyed/prior-1)).tolist())
    print(k,report[k])
(P/'review/s4/brightness.json').write_text(json.dumps(report,indent=2)+'\n')
for k,row in report.items():
    lo,hi=limits[k]
    assert all(lo<=v<=hi for v in row['estimated_by_lod']),k
