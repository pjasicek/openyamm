"""Shared head and body textures, 9 pairs of ramps at all distances, four independent shadow proxies."""
from layout import *
from palettes import looks,ramps
import shutil
clay=W/'clay.glb'
if not Glb(model).d.get('images'):shutil.copyfile(model,clay)
g=Glb(clay)
d=g.d
K='KHR_materials_variants'
d.update(extensionsUsed=[K],extensions={K:dict(variants=[dict(name=k) for k in looks])},
         materials=[],meshes=[],images=[],textures=[])
ramp=ramps()
source_indices=[]
def textured(name,level,p):
    loc=W/'tmp' if level else T
    prefix=name+str(level) if level else name
    maps={}
    for key in ['base','normal','orm','mask']:
        path=loc/f'{prefix}_{key}.png'
        maps[key]=dict(index=image_data(g,prefix+'_'+key,path.read_bytes()))
    mask=np.array(Image.open(path))
    print(prefix,mask.shape[0],'region pixels',(mask>127).sum((0,1)))
    assert mask[:,:,0].any() and (name=='body' or mask[:,:,1].any())
    variants=[]
    p['material']=len(d['materials'])
    for i,skin in enumerate(looks):
        variants.append(dict(material=len(d['materials']),variants=[i]))
        d['materials'].append(dict(name=prefix+'_'+skin,normalTexture=maps['normal'],
            pbrMetallicRoughness=dict(baseColorTexture=maps['base'],metallicRoughnessTexture=maps['orm'],metallicFactor=0),
            extras=dict(openyamm_region_ramps=ramp[skin],openyamm_region_mask=maps['mask'],openyamm_specular=0.,openyamm_edge_darkening=.35)))
    p['extensions']={K:dict(mappings=variants)}
def fit(i):
    if i==0:return v
    pos=v.copy()
    y=v[:,1]
    if i>=2:
        # Keep a flat foot when the separate heel and sole give way to a single boot.
        boot=np.char.endswith(tags,'boot')
        pos[boot,1]=np.interp(y[boot],[.016,.029,.051,.23],[0,.012,.051,.23])
    if i>=4:
        brace=np.char.endswith(tags,'brace')
        pos[brace,1]=.586+(y[brace]-.586)*1.32
        pos[np.char.endswith(tags,'sleeve')&(y<.65),1]-=.012
    if i<4:
        pos[tags=='shirt']*=1-np.interp(y[tags=='shirt'],[.676,.701,.775],[0,.19,.38])[:,None]*[1,0,1]
        pos[tags=='seat']*=[.94,1,.92]
        pos[(tags=='face')&(y>1.17)]*=[.88,1,.91]
        pos[(tags=='face')&(v[:,2]<.03)]*=[.89,1,.74]
        if i>=2:
            pos[tags=='hook']*=[1.035,1,1.025]
            pos[tags=='nape']*=[1.05,1,1.09]
            pos[tags=='throat']*=[1.12,1,1.12]
            pos[tags=='belt']*=[1.04,1,1.045]
    # Coarse lapels span the concavity below the chest. Let the back of the beard bridge them.
    if 1<=i<=3:
        hair=pos[tags=='beard'].reshape(12,44,3)
        if i==1:
            # Keep the decimated tip inside the two sides through the stroke.
            hair[10,:,0]*=.85
            hair[11,:35,2]+=.010
        else:
            if i==3:
                hair[5:7,35:,2]+=.017
                hair[6,[35,43],2]-=.009  # Keep both outer corners behind the side seam.
            hair[7,35:,2]+=.008
            hair[8,35:,2]+=.018
            hair[9:,:,2]+=.014
        pos[tags=='beard']=hair.reshape(-1,3)
    return pos
for i in range(8):
    xyz=fit(i)
    title='Dwarf'+(f'_LOD{i%4}' if i%4 else '')+('_Shadow' if i>=4 else '')
    m=dict(name=title,primitives=[])
    if not i:m['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
    else:q=np.load(U/f'far{i}.npz')
    if i<4:
        for name in order:
            tri,uv=frozen(name) if i==0 else (q[name],q[name+'_uv'])
            p,idx=geometry(g,tri,uv,xyz=xyz)
            if not i:source_indices.extend(idx)
            textured(name,i,p)
            m['primitives'].append(p)
    else:m['primitives'].append(geometry(g,q['f'],xyz=xyz)[0])
    d['meshes'].append(m)
    count=sum(d['accessors'][p['indices']]['count']//3 for p in m['primitives'])
    print(title,count)
    assert count<=[12000,4000,1600,900,1200,1000,600,350][i],(title,count)
assert len(d['images'])==32
g.write(model)
np.save(W/'tags.npy',tags[source_indices])
np.save(W/'indices.npy',source_indices)
orig=Glb(clay)
assert orig.d['animations']==d['animations'] and orig.d['nodes']==d['nodes'] and orig.d['skins']==d['skins']
assert orig.B==g.B[:len(orig.B)]
print('all tracks, nodes, skin, bind and weights unchanged from prefreeze')
for file in (model,club):shutil.copyfile(file,P/'ready'/file.name)
